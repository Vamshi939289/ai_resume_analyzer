from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from accounts.models import User
from utils.nlp import analyze, extract_education, extract_skills

SAMPLE = """Asha Rao
asha@example.com | 9876543210
Summary: Python developer with 2 years experience building web apps.
Skills: Python, Django, MySQL, Git, REST API, HTML, CSS, JavaScript. Teamwork and communication.
Experience
Software Intern, Acme Corp  Jan 2023 - Present
Education
B.Tech in Computer Science, JNTU Hyderabad, 2023
Projects: Built a job portal serving 500 users, improving speed by 30%.
Certification: AWS Cloud Practitioner"""


class NlpTests(SimpleTestCase):
    def test_skill_extraction(self):
        s = extract_skills(SAMPLE)
        for k in ("python", "django", "mysql", "git"):
            self.assertIn(k, s["technical"])
        self.assertIn("teamwork", s["soft"])
        self.assertNotIn("java", s["technical"])  # 'javascript' must not match 'java'

    def test_education_and_analysis(self):
        self.assertTrue(extract_education(SAMPLE))
        r = analyze(SAMPLE)
        self.assertTrue(0 <= r["score"] <= 100)
        self.assertTrue(r["experience"])
        self.assertTrue(r["recommended_roles"])
        self.assertTrue(r["recommended_domains"])
        self.assertIn("Web Development", [d["domain"] for d in r["recommended_domains"]])


class UploadTests(TestCase):
    def setUp(self):
        User.objects.create_user("s", "s@example.com", "pw12345!x", role="seeker")
        self.client.login(username="s", password="pw12345!x")

    def test_rejects_non_pdf(self):
        f = SimpleUploadedFile("cv.pdf", b"not really a pdf", content_type="application/pdf")
        r = self.client.post(reverse("resumes:upload"), {"file": f}, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(r.status_code, 400)

    def test_rejects_wrong_extension(self):
        f = SimpleUploadedFile("cv.txt", b"%PDF-1.4 hi", content_type="text/plain")
        r = self.client.post(reverse("resumes:upload"), {"file": f}, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(r.status_code, 400)
