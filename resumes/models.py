import os
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


def validate_pdf(f):
    """Extension, size and magic-byte check (extension alone is trivially spoofed)."""
    if os.path.splitext(f.name)[1].lower() != ".pdf":
        raise ValidationError("Only PDF files are allowed.")
    if f.size > settings.MAX_RESUME_SIZE_MB * 1024 * 1024:
        raise ValidationError(f"File too large (max {settings.MAX_RESUME_SIZE_MB} MB).")
    head = f.read(5)
    f.seek(0)
    if head != b"%PDF-":
        raise ValidationError("File content is not a valid PDF.")


def resume_path(instance, filename):
    return f"resumes/user_{instance.user_id}/{filename}"


class Resume(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resumes")
    file = models.FileField(upload_to=resume_path, validators=[validate_pdf])
    extracted_text = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.user.username} - {os.path.basename(self.file.name)}"


class ResumeAnalysis(models.Model):
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name="analysis")
    score = models.FloatField(default=0)  # estimate 0-100, not a guarantee of suitability
    education = models.JSONField(default=list)
    experience = models.JSONField(default=list)
    keywords = models.JSONField(default=list)
    suggestions = models.JSONField(default=list)
    recommended_roles = models.JSONField(default=list)
    recommended_domains = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)


class ExtractedSkill(models.Model):
    class Kind(models.TextChoices):
        TECHNICAL = "technical", "Technical"
        SOFT = "soft", "Soft"

    analysis = models.ForeignKey(ResumeAnalysis, on_delete=models.CASCADE, related_name="skills")
    name = models.CharField(max_length=60)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.TECHNICAL)

    class Meta:
        unique_together = ("analysis", "name")
