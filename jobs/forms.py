from django import forms
from resumes.models import Resume
from .models import Job, JobApplication, JobSkill


class JobForm(forms.ModelForm):
    skills = forms.CharField(help_text="Comma-separated, e.g. python, django, sql", required=False)

    class Meta:
        model = Job
        fields = ("title", "description", "location", "employment_type", "experience_level",
                  "salary_min", "salary_max", "is_active")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
            "salary_min": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "salary_max": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
        }

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        if self.instance.pk:
            self.fields["skills"].initial = ", ".join(s.name for s in self.instance.skills.all())
        for n, f in self.fields.items():
            f.widget.attrs["class"] = "form-check-input" if n == "is_active" else (
                "form-select" if isinstance(f.widget, forms.Select) else "form-control")

    def clean_skills(self):
        seen = []
        for s in self.cleaned_data["skills"].split(","):
            s = s.strip().lower()[:60]
            if s and s not in seen:
                seen.append(s)
        return seen[:30]

    def save_skills(self, job):
        job.skills.all().delete()
        JobSkill.objects.bulk_create([JobSkill(job=job, name=n) for n in self.cleaned_data["skills"]])


class JobApplicationForm(forms.ModelForm):
    resume_file = forms.FileField(
        label="Upload a new resume (PDF)",
        help_text="Upload a text-based PDF; it will be analyzed automatically.",
        required=False,
        validators=Resume._meta.get_field("file").validators,
    )

    class Meta:
        model = JobApplication
        fields = ("resume", "cover_letter")
        widgets = {"cover_letter": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["resume"].queryset = user.resumes.filter(analysis__isnull=False) if user else Resume.objects.none()
        self.fields["resume"].required = False
        self.fields["resume"].label = "Choose an analyzed resume"
        self.fields["resume"].help_text = "Choose this or upload a new PDF below."
        self.fields["resume_file"].widget.attrs["accept"] = ".pdf,application/pdf"
        self.fields["cover_letter"].required = False
        for name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned_data = super().clean()
        resume = cleaned_data.get("resume")
        resume_file = cleaned_data.get("resume_file")
        if not resume and not resume_file:
            self.add_error("resume_file", "Choose an analyzed resume or upload a PDF.")
        elif resume and resume_file:
            self.add_error("resume_file", "Choose an existing resume or upload a new one, not both.")
        return cleaned_data
