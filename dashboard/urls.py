from django.urls import path
from . import views

app_name = "dashboard"
urlpatterns = [
    path("", views.home, name="home"),
    path("seeker/", views.seeker, name="seeker"),
    path("recruiter/", views.recruiter, name="recruiter"),
    path("admin-panel/", views.admin_dashboard, name="admin"),
]
