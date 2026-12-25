from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from accounts.decorators import role_required
from accounts.models import User
from jobs.models import Job, JobApplication
from resumes.models import ResumeAnalysis


@login_required
def home(request):
    u = request.user
    if u.is_site_admin:
        return redirect("dashboard:admin")
    return redirect("dashboard:recruiter" if u.is_recruiter else "dashboard:seeker")


@role_required("seeker")
def seeker(request):
    return render(request, "dashboard/seeker.html")


@role_required("recruiter")
def recruiter(request):
    jobs = Job.objects.filter(posted_by=request.user)
    return render(request, "dashboard/recruiter.html", {
        "job_count": jobs.count(),
        "application_count": JobApplication.objects.filter(job__in=jobs).count(),
    })


@role_required("admin")
def admin_dashboard(request):
    ctx = {
        "total_users": User.objects.count(),
        "seekers": User.objects.filter(role="seeker").count(),
        "recruiters": User.objects.filter(role="recruiter").count(),
        "jobs": Job.objects.count(),
        "applications": JobApplication.objects.count(),
        "analyses": ResumeAnalysis.objects.count(),
    }
    return render(request, "dashboard/admin.html", ctx)
