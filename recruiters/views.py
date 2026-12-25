from django.contrib import messages
from django.shortcuts import redirect, render

from accounts.decorators import role_required
from .forms import CompanyForm
from .models import RecruiterProfile


@role_required("recruiter")
def company_edit(request):
    profile, _ = RecruiterProfile.objects.get_or_create(user=request.user)
    form = CompanyForm(request.POST or None, instance=profile.company)
    if request.method == "POST" and form.is_valid():
        profile.company = form.save()
        profile.save()
        messages.success(request, "Company profile saved.")
        return redirect("jobs:manage")
    return render(request, "recruiters/company_form.html", {"form": form})
