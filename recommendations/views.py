from django.contrib import messages
from django.shortcuts import redirect, render

from accounts.decorators import role_required
from jobs.views import _list_ctx, ranked_jobs
from .models import Recommendation


@role_required("seeker")
def recommended(request):
    resume, items = ranked_jobs(request.user, request.GET)
    if not resume:
        messages.info(request, "Upload and analyze a resume to get recommendations.")
        return redirect("resumes:upload")
    for r in items:  # persist so history/analytics can use them
        Recommendation.objects.update_or_create(
            resume=resume, job=r["job"],
            defaults={"match_percentage": r["score"], "matching_skills": r["matching"], "missing_skills": r["missing"]})
    return render(request, "jobs/list.html", _list_ctx(request, "Recommended for You", items, resume))
