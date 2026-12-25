from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from resumes.models import Resume
from resumes.services import analyze_resume
from utils.pdf_extractor import ExtractionError
from utils.matching import rank
from .filters import filter_jobs
from .forms import JobApplicationForm, JobForm
from .models import Job, JobApplication, SavedJob


def latest_resume(user):
    return Resume.objects.filter(user=user, analysis__isnull=False).select_related("analysis").first()


def ranked_jobs(user, params, limit=50):
    """Filtered active jobs; ranked by match score if the seeker has an analyzed resume."""
    qs = filter_jobs(Job.objects.filter(is_active=True).select_related("company").prefetch_related("skills"), params)
    resume = latest_resume(user)
    if not resume:
        return None, [{"job": j} for j in qs[:limit]]
    skills = resume.analysis.skills.values_list("name", flat=True)
    return resume, rank(resume.extracted_text, skills, qs[:200])[:limit]


def _list_ctx(request, title, items, resume):
    return {"title": title, "items": items, "resume": resume, "p": request.GET,
            "saved_ids": set(SavedJob.objects.filter(user=request.user).values_list("job_id", flat=True)),
            "levels": Job.Level.choices, "types": Job.EmploymentType.choices}


@role_required("seeker")
def job_list(request):
    resume, items = ranked_jobs(request.user, request.GET)
    if request.GET.get("sort") == "newest" or not resume:
        items.sort(key=lambda r: r["job"].created_at, reverse=True)
    return render(request, "jobs/list.html", _list_ctx(request, "Browse Jobs", items, resume))


@login_required
def job_detail(request, pk):
    job = get_object_or_404(Job.objects.select_related("company").prefetch_related("skills"), pk=pk)
    if not job.is_active and job.posted_by != request.user and not request.user.is_site_admin:
        raise PermissionDenied
    match = None
    if request.user.is_seeker:
        resume = latest_resume(request.user)
        if resume:
            match = rank(resume.extracted_text, resume.analysis.skills.values_list("name", flat=True), [job])[0]
    saved = SavedJob.objects.filter(user=request.user, job=job).exists()
    application = None
    application_form = None
    if request.user.is_seeker:
        application = JobApplication.objects.filter(job=job, applicant=request.user).first()
        if not application:
            application_form = JobApplicationForm(user=request.user)
    return render(request, "jobs/detail.html", {
        "job": job, "match": match, "saved": saved,
        "application": application, "application_form": application_form,
    })


@role_required("seeker")
@require_POST
def apply(request, pk):
    job = get_object_or_404(Job, pk=pk, is_active=True)
    if JobApplication.objects.filter(job=job, applicant=request.user).exists():
        messages.info(request, "You have already applied to this job.")
        return redirect("jobs:detail", pk=pk)
    form = JobApplicationForm(request.POST, request.FILES, user=request.user)
    if form.is_valid():
        resume = form.cleaned_data["resume"]
        uploaded_resume = form.cleaned_data["resume_file"]
        if uploaded_resume:
            resume = Resume.objects.create(user=request.user, file=uploaded_resume)
            try:
                analyze_resume(resume)
            except ExtractionError as exc:
                resume.file.delete(save=False)
                resume.delete()
                messages.error(request, str(exc))
                return redirect("jobs:detail", pk=pk)
        application = form.save(commit=False)
        application.job = job
        application.applicant = request.user
        application.resume = resume
        application.match_score = rank(
            application.resume.extracted_text,
            application.resume.analysis.skills.values_list("name", flat=True),
            [job],
        )[0]["score"]
        application.save()
        messages.success(request, "Application submitted.")
    else:
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
    return redirect("jobs:detail", pk=pk)


@role_required("seeker")
def applications(request):
    items = JobApplication.objects.filter(applicant=request.user).select_related(
        "job", "job__company", "resume"
    )
    return render(request, "jobs/applications.html", {"applications": items})


@role_required("seeker")
@require_POST
def toggle_save(request, pk):
    job = get_object_or_404(Job, pk=pk, is_active=True)
    obj, created = SavedJob.objects.get_or_create(user=request.user, job=job)
    if not created:
        obj.delete()
    messages.success(request, "Job saved." if created else "Removed from saved jobs.")
    nxt = request.POST.get("next", "")
    ok = url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()})
    return redirect(nxt if ok else "jobs:list")


@role_required("seeker")
def saved_jobs(request):
    jobs = Job.objects.filter(savedjob__user=request.user).select_related("company").prefetch_related("skills")
    items = [{"job": j} for j in jobs]
    return render(request, "jobs/list.html", {**_list_ctx(request, "Saved Jobs", items, None), "no_filters": True})


# ---------- recruiter ----------
def _my_company(request):
    profile = getattr(request.user, "recruiter_profile", None)
    return profile.company if profile and profile.company else None


@role_required("recruiter")
def manage(request):
    jobs = Job.objects.filter(posted_by=request.user).prefetch_related("skills")
    return render(request, "jobs/manage.html", {"jobs": jobs, "company": _my_company(request)})


@role_required("recruiter")
def applicants(request, pk):
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    applications = job.applications.select_related("applicant", "resume").order_by("-match_score")
    return render(request, "jobs/applications_manage.html", {
        "job": job,
        "applications": applications,
        "statuses": JobApplication.Status.choices,
    })


@role_required("recruiter")
@require_POST
def update_application_status(request, pk, application_pk):
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    application = get_object_or_404(job.applications, pk=application_pk)
    status = request.POST.get("status")
    if status in JobApplication.Status.values:
        application.status = status
        application.save(update_fields=["status"])
        messages.success(request, "Application status updated.")
    else:
        messages.error(request, "Invalid application status.")
    return redirect("jobs:applicants", pk=pk)


@role_required("recruiter")
def job_form(request, pk=None):
    company = _my_company(request)
    if not company:
        messages.info(request, "Create your company profile before posting jobs.")
        return redirect("recruiters:company")
    job = get_object_or_404(Job, pk=pk, posted_by=request.user) if pk else None  # owner only
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.posted_by, obj.company = request.user, company
        obj.save()
        form.save_skills(obj)
        messages.success(request, "Job saved.")
        return redirect("jobs:manage")
    return render(request, "jobs/form.html", {"form": form, "editing": bool(job)})


@role_required("recruiter")
@require_POST
def job_delete(request, pk):
    get_object_or_404(Job, pk=pk, posted_by=request.user).delete()
    messages.success(request, "Job deleted.")
    return redirect("jobs:manage")
