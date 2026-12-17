from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AuthTests(TestCase):
    def test_register_page(self):
        response = self.client.get(reverse("users:register"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Создать аккаунт")

    def test_register_creates_user_with_hashed_password(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "very-strong-pass-123",
                "password2": "very-strong-pass-123",
            },
        )
        self.assertRedirects(response, reverse("users:login"))
        user = User.objects.get(username="newuser")
        self.assertEqual(user.email, "new@example.com")
        self.assertNotEqual(user.password, "very-strong-pass-123")
        self.assertTrue(user.check_password("very-strong-pass-123"))

    def test_register_rejects_password_mismatch(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "username": "mismatch",
                "email": "mismatch@example.com",
                "password1": "very-strong-pass-123",
                "password2": "another-pass-456",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="mismatch").exists())

    def test_login_page_and_login(self):
        user = User.objects.create_user(username="tester", password="pass12345")
        self.assertEqual(self.client.get(reverse("users:login")).status_code, 200)
        response = self.client.post(reverse("users:login"), {"username": "tester", "password": "pass12345"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(str(self.client.session.get("_auth_user_id")), str(user.pk))

    def test_logout(self):
        user = User.objects.create_user(username="tester", password="pass12345")
        self.client.force_login(user)
        response = self.client.post(reverse("users:logout"))
        self.assertRedirects(response, "/")
        self.assertNotIn("_auth_user_id", self.client.session)
