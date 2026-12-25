from django.contrib import admin
from .models import Job, JobApplication, JobSkill, SavedJob


class SkillInline(admin.TabularInline):
    model = JobSkill


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "location", "is_active", "created_at")
    inlines = [SkillInline]


admin.site.register(JobApplication)
admin.site.register(SavedJob)
