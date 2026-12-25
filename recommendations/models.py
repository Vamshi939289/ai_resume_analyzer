from django.db import models
from jobs.models import Job
from resumes.models import Resume


class Recommendation(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="recommendations")
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="recommendations")
    match_percentage = models.FloatField()
    matching_skills = models.JSONField(default=list)
    missing_skills = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-match_percentage"]
        unique_together = ("resume", "job")
