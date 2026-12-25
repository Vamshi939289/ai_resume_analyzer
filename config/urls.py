from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("accounts/", include("allauth.urls")),
    path("resumes/", include("resumes.urls")),
    path("jobs/", include("jobs.urls")),
    path("recruiter/", include("recruiters.urls")),
    path("recommendations/", include("recommendations.urls")),
    path("", include("dashboard.urls")),
]
# NOTE: resumes are private; they are served later through a permission-checked view, not MEDIA_URL.
