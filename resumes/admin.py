from django.contrib import admin
from .models import ExtractedSkill, Resume, ResumeAnalysis

admin.site.register(Resume)
admin.site.register(ResumeAnalysis)
admin.site.register(ExtractedSkill)
