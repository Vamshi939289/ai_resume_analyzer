from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from recruiters.models import Company


class Job(models.Model):
    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full-time"
        PART_TIME = "part_time", "Part-time"
        CONTRACT = "contract", "Contract"
        INTERNSHIP = "internship", "Internship"

    class Level(models.TextChoices):
        FRESHER = "fresher", "Fresher (0-1 yrs)"
        JUNIOR = "junior", "Junior (1-3 yrs)"
        MID = "mid", "Mid (3-6 yrs)"
        SENIOR = "senior", "Senior (6+ yrs)"

    posted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="jobs")
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="jobs")
    title = models.CharField(max_length=160)
    description = models.TextField()
    location = models.CharField(max_length=120)
    employment_type = models.CharField(max_length=12, choices=EmploymentType.choices, default=EmploymentType.FULL_TIME)
    experience_level = models.CharField(max_length=10, choices=Level.choices, default=Level.FRESHER)
    salary_min = models.DecimalField(
        "Minimum salary (LPA)", max_digits=7, decimal_places=2, null=True, blank=True,
        help_text="Annual salary in lakhs per annum (LPA).", validators=[MinValueValidator(0)],
    )
    salary_max = models.DecimalField(
        "Maximum salary (LPA)", max_digits=7, decimal_places=2, null=True, blank=True,
        help_text="Annual salary in lakhs per annum (LPA).", validators=[MinValueValidator(0)],
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.salary_min is not None and self.salary_max is not None and self.salary_min > self.salary_max:
            raise ValidationError("Minimum salary cannot exceed maximum salary.")

    def __str__(self):
        return f"{self.title} @ {self.company}"


class JobSkill(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="skills")
    name = models.CharField(max_length=60)

    class Meta:
        unique_together = ("job", "name")

    def __str__(self):
        return self.name


class JobApplication(models.Model):
    class Status(models.TextChoices):
        APPLIED = "applied", "Applied"
        REVIEWING = "reviewing", "Under Review"
        SHORTLISTED = "shortlisted", "Shortlisted"
        REJECTED = "rejected", "Rejected"
        HIRED = "hired", "Hired"

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="applications")
    resume = models.ForeignKey("resumes.Resume", on_delete=models.SET_NULL, null=True, blank=True)
    cover_letter = models.TextField(blank=True)
    match_score = models.FloatField(default=0)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("job", "applicant")
        ordering = ["-applied_at"]


class SavedJob(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_jobs")
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "job")
