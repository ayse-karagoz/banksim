from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from apps.accounts.models import BankAccount, UserProfile
from apps.core.constants import STARTING_BALANCE


class AccountSignalTest(TestCase):
    def test_user_creation_opens_profile_and_account(self):
        user = User.objects.create_user(username="alice", password="secret123")

        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        account = user.profile.account
        self.assertEqual(account.balance, STARTING_BALANCE)
        self.assertTrue(account.account_number.startswith("TR"))
        self.assertEqual(len(account.account_number), 18)

    def test_register_view_updates_base_currency_and_logs_user_in(self):
        client = Client()

        response = client.post(
            reverse("register"),
            data={
                "username": "usduser",
                "first_name": "USD",
                "last_name": "User",
                "email": "usd@example.com",
                "base_currency": "USD",
                "password1": "ComplexPass123",
                "password2": "ComplexPass123",
            },
            follow=True,
        )

        self.assertRedirects(response, reverse("core:dashboard"))
        user = User.objects.get(username="usduser")
        self.assertEqual(user.profile.account.base_currency, "USD")
        self.assertTrue(response.context["user"].is_authenticated)


class AccountViewAccessTest(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="secret123")
        self.other = User.objects.create_user(username="other", password="secret123")
        self.staff = User.objects.create_user(
            username="staff", password="secret123", is_staff=True
        )

    def test_profile_requires_login(self):
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_non_staff_cannot_view_other_user_detail(self):
        self.client.login(username="owner", password="secret123")
        response = self.client.get(
            reverse("accounts:user_detail", kwargs={"pk": self.other.pk})
        )
        self.assertEqual(response.status_code, 403)

    def test_staff_can_view_user_list(self):
        self.client.login(username="staff", password="secret123")
        response = self.client.get(reverse("accounts:user_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "owner")
        self.assertContains(response, "other")

    def test_system_accounts_are_hidden_from_staff_list(self):
        self.client.login(username="staff", password="secret123")
        response = self.client.get(reverse("accounts:user_list"))
        visible_accounts = list(response.context["users"])
        self.assertTrue(
            all(not user.profile.account.is_system for user in visible_accounts)
        )
        self.assertGreaterEqual(BankAccount.objects.filter(is_system=True).count(), 2)
