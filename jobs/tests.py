from decimal import Decimal
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.test import override_settings
from django.urls import reverse

from accounts.models import User
from recruiters.models import Company, RecruiterProfile
from resumes.models import ExtractedSkill, ResumeAnalysis
from .filters import filter_jobs
from .models import Job, JobApplication, JobSkill


class JobTests(TestCase):
    def setUp(self):
        self.rec = User.objects.create_user("rec", "r@x.com", "pw12345!x", role="recruiter")
        self.rec2 = User.objects.create_user("rec2", "r2@x.com", "pw12345!x", role="recruiter")
        self.seeker = User.objects.create_user("s", "s@x.com", "pw12345!x", role="seeker")
        self.co = Company.objects.create(name="Acme")
        RecruiterProfile.objects.create(user=self.rec, company=self.co)
        self.job = Job.objects.create(posted_by=self.rec, company=self.co, title="Python Dev", description="d",
                                      location="Hyderabad", salary_min=5, salary_max=10)
        JobSkill.objects.create(job=self.job, name="python")

    def test_recruiter_creates_job_with_skills(self):
        self.client.login(username="rec", password="pw12345!x")
        r = self.client.post(reverse("jobs:create"), {
            "title": "Data Analyst", "description": "SQL work", "location": "Pune", "employment_type": "full_time",
            "experience_level": "fresher", "salary_min": "3.5", "salary_max": "5.0",
            "skills": "SQL, Excel, sql", "is_active": "on"})
        self.assertRedirects(r, reverse("jobs:manage"))
        job = Job.objects.get(title="Data Analyst")
        self.assertEqual(job.skills.count(), 2)
        self.assertEqual(job.salary_min, Decimal("3.5"))
        self.assertEqual(job.salary_max, Decimal("5.0"))

    def test_invalid_salary_rejected(self):
        self.client.login(username="rec", password="pw12345!x")
        r = self.client.post(reverse("jobs:create"), {
            "title": "X", "description": "d", "location": "L", "employment_type": "full_time",
            "experience_level": "fresher", "salary_min": 20, "salary_max": 10, "skills": ""})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Job.objects.filter(title="X").exists())

        r = self.client.post(reverse("jobs:create"), {
            "title": "Negative", "description": "d", "location": "L", "employment_type": "full_time",
            "experience_level": "fresher", "salary_min": "-1.0", "salary_max": "2.0", "skills": ""})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Job.objects.filter(title="Negative").exists())

    def test_other_recruiter_cannot_edit_or_delete(self):
        self.client.login(username="rec2", password="pw12345!x")
        # rec2 has no company -> redirected; delete must 404 regardless
        self.assertEqual(self.client.post(reverse("jobs:delete", args=[self.job.pk])).status_code, 404)

    def test_seeker_blocked_from_manage_and_recruiter_from_browse(self):
        self.client.login(username="s", password="pw12345!x")
        self.assertEqual(self.client.get(reverse("jobs:manage")).status_code, 403)
        self.client.login(username="rec", password="pw12345!x")
        self.assertEqual(self.client.get(reverse("jobs:list")).status_code, 403)

    def test_filters_and_save_toggle(self):
        Job.objects.create(
            posted_by=self.rec, company=self.co, title="Junior Dev", description="d",
            location="Pune", salary_min=Decimal("3.5"), salary_max=Decimal("5.0"),
        )
        qs = Job.objects.all()
        self.assertEqual(filter_jobs(qs, {"location": "hyder"}).count(), 1)
        self.assertEqual(filter_jobs(qs, {"skill": "java"}).count(), 0)
        self.assertEqual(filter_jobs(qs, {"salary_min": "8"}).count(), 1)
        self.assertEqual(filter_jobs(qs, {"salary_max": "4.0"}).count(), 1)
        self.assertEqual(filter_jobs(qs, {"salary_min": "abc"}).count(), 2)
        self.client.login(username="s", password="pw12345!x")
        self.client.post(reverse("jobs:save", args=[self.job.pk]))
        self.assertEqual(self.seeker.saved_jobs.count(), 1)
        self.client.post(reverse("jobs:save", args=[self.job.pk]))
        self.assertEqual(self.seeker.saved_jobs.count(), 0)

    def test_job_detail_shows_recruiter_company_profile(self):
        self.co.website = "https://acme.example.com"
        self.co.industry = "Software"
        self.co.location = "Hyderabad"
        self.co.description = "We build useful software."
        self.co.save()
        self.client.login(username="s", password="pw12345!x")
        response = self.client.get(reverse("jobs:detail", args=[self.job.pk]))
        self.assertContains(response, "About Acme")
        self.assertContains(response, "Software")
        self.assertContains(response, "We build useful software.")
        self.assertContains(response, "https://acme.example.com")
        self.assertContains(response, "5.0–10.0 LPA")

    def test_seeker_can_apply_and_recruiter_can_manage_status(self):
        resume = __import__("resumes.models", fromlist=["Resume"]).Resume.objects.create(
            user=self.seeker,
            file=__import__("django.core.files.uploadedfile", fromlist=["SimpleUploadedFile"]).SimpleUploadedFile(
                "resume.pdf", b"%PDF-1.4 test"
            ),
        )
        from resumes.models import ResumeAnalysis
        ResumeAnalysis.objects.create(resume=resume, score=80)

        self.client.login(username="s", password="pw12345!x")
        r = self.client.post(reverse("jobs:apply", args=[self.job.pk]), {
            "resume": resume.pk,
            "cover_letter": "Interested",
        })
        self.assertRedirects(r, reverse("jobs:detail", args=[self.job.pk]))

        application = JobApplication.objects.get(job=self.job, applicant=self.seeker)
        self.assertEqual(application.cover_letter, "Interested")

        self.client.login(username="rec", password="pw12345!x")
        r = self.client.post(reverse("jobs:application-status", args=[self.job.pk, application.pk]), {
            "status": "shortlisted",
        })
        self.assertRedirects(r, reverse("jobs:applicants", args=[self.job.pk]))
        application.refresh_from_db()
        self.assertEqual(application.status, "shortlisted")

    def test_seeker_can_apply_with_uploaded_resume(self):
        self.client.login(username="s", password="pw12345!x")
        response = self.client.get(reverse("jobs:detail", args=[self.job.pk]))
        self.assertContains(response, 'name="resume_file"')
        self.assertContains(response, 'enctype="multipart/form-data"')

        def fake_analyze_resume(resume):
            resume.extracted_text = "Python developer with Django experience."
            resume.save(update_fields=["extracted_text"])
            analysis = ResumeAnalysis.objects.create(resume=resume, score=75)
            ExtractedSkill.objects.create(analysis=analysis, name="python")

        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            with patch("jobs.views.analyze_resume", side_effect=fake_analyze_resume) as analyze:
                response = self.client.post(reverse("jobs:apply", args=[self.job.pk]), {
                    "resume_file": SimpleUploadedFile(
                        "application-resume.pdf", b"%PDF-1.4 test resume",
                        content_type="application/pdf",
                    ),
                    "cover_letter": "Interested",
                })

            self.assertRedirects(response, reverse("jobs:detail", args=[self.job.pk]))
            analyze.assert_called_once()
            application = JobApplication.objects.get(job=self.job, applicant=self.seeker)
            self.assertTrue(application.resume.file.name.endswith("application-resume.pdf"))
            self.assertTrue(application.resume.analysis.skills.filter(name="python").exists())
