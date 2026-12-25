from django.urls import path
from . import views

app_name = "jobs"
urlpatterns = [
    path("", views.job_list, name="list"),
    path("saved/", views.saved_jobs, name="saved"),
    path("applications/", views.applications, name="applications"),
    path("manage/", views.manage, name="manage"),
    path("manage/new/", views.job_form, name="create"),
    path("manage/<int:pk>/edit/", views.job_form, name="edit"),
    path("manage/<int:pk>/delete/", views.job_delete, name="delete"),
    path("manage/<int:pk>/applicants/", views.applicants, name="applicants"),
    path("manage/<int:pk>/applicants/<int:application_pk>/status/", views.update_application_status, name="application-status"),
    path("<int:pk>/", views.job_detail, name="detail"),
    path("<int:pk>/save/", views.toggle_save, name="save"),
    path("<int:pk>/apply/", views.apply, name="apply"),
]
