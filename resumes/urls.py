from django.urls import path
from . import views

app_name = "resumes"
urlpatterns = [
    path("upload/", views.upload, name="upload"),
    path("history/", views.history, name="history"),
    path("<int:pk>/", views.result, name="result"),
    path("<int:pk>/delete/", views.delete, name="delete"),
]
