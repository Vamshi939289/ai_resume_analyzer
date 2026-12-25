from django.test import TestCase
from django.urls import reverse
from .models import User


class AuthTests(TestCase):
    def test_login_page_shows_resume_art_and_social_signin_options(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertContains(response, "Job Recommendation System")
        self.assertContains(response, "login-hero-art")
        self.assertContains(response, "Continue with Google")
        self.assertContains(response, "Continue with GitHub")
        self.assertNotContains(response, "i.ytimg.com")
        self.assertNotContains(response, "Pick up")

    def test_login_accepts_email_address(self):
        User.objects.create_user("asha", "asha@example.com", "pw12345!x")
        response = self.client.post(reverse("accounts:login"), {
            "username": "asha@example.com",
            "password": "pw12345!x",
        })
        self.assertRedirects(response, reverse("dashboard:home"), fetch_redirect_response=False)

    def test_register_seeker_and_redirect(self):
        r = self.client.post(reverse("accounts:register"), {
            "username": "asha", "email": "asha@example.com", "first_name": "Asha", "last_name": "K",
            "role": "seeker", "password1": "Str0ng!Pass#9", "password2": "Str0ng!Pass#9"})
        self.assertRedirects(r, reverse("dashboard:home"), fetch_redirect_response=False)
        self.assertEqual(User.objects.get(username="asha").role, "seeker")

    def test_cannot_self_register_as_admin(self):
        r = self.client.post(reverse("accounts:register"), {
            "username": "evil", "email": "e@example.com", "role": "admin",
            "password1": "Str0ng!Pass#9", "password2": "Str0ng!Pass#9"})
        self.assertFalse(User.objects.filter(username="evil").exists())

    def test_role_based_access(self):
        User.objects.create_user("rec", "r@example.com", "pw12345!x", role="recruiter")
        self.client.login(username="rec", password="pw12345!x")
        self.assertEqual(self.client.get(reverse("dashboard:seeker")).status_code, 403)
        self.assertEqual(self.client.get(reverse("dashboard:recruiter")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:admin")).status_code, 403)
