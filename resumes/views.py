from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from utils.pdf_extractor import ExtractionError
from .forms import ResumeUploadForm
from .models import Resume
from .services import analyze_resume


@role_required("seeker")
def upload(request):
    if request.method == "POST":
        form = ResumeUploadForm(request.POST, request.FILES)
        is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"
        error = None
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()
            try:
                analysis = analyze_resume(resume)
                url = reverse("resumes:result", args=[resume.pk])
                if is_ajax:
                    return JsonResponse({"ok": True, "redirect": url})
                return redirect(url)
            except ExtractionError as exc:
                resume.delete()
                error = str(exc)
        else:
            error = " ".join(e for errs in form.errors.values() for e in errs)
        if is_ajax:
            return JsonResponse({"ok": False, "error": error}, status=400)
        messages.error(request, error)
    return render(request, "resumes/upload.html", {"form": ResumeUploadForm()})


@role_required("seeker")
def result(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)  # ownership enforced
    analysis = resume.analysis
    return render(request, "resumes/result.html", {
        "resume": resume, "analysis": analysis,
        "tech": analysis.skills.filter(kind="technical"), "soft": analysis.skills.filter(kind="soft")})


@role_required("seeker")
def history(request):
    return render(request, "resumes/history.html", {
        "resumes": Resume.objects.filter(user=request.user).select_related("analysis")})


@role_required("seeker")
@require_POST
def delete(request, pk):
    get_object_or_404(Resume, pk=pk, user=request.user).delete()
    messages.success(request, "Resume deleted.")
    return redirect("resumes:history")
