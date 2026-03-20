import secrets
import string

from django.contrib.auth.models import User
from django.db import models

from apps.core.constants import CURRENCY_CHOICES, STARTING_BALANCE


def generate_account_number() -> str:
    """Generate a unique account number with a fixed TR prefix."""
    digits = "".join(secrets.choice(string.digits) for _ in range(16))
    return f"TR{digits}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Profile<{self.user.username}>"


class BankAccountQuerySet(models.QuerySet):
    def user_visible(self):
        return self.filter(is_system=False)


class BankAccount(models.Model):
    profile = models.OneToOneField(
        UserProfile, on_delete=models.CASCADE, related_name="account"
    )
    account_number = models.CharField(max_length=20, unique=True, blank=True)
    balance = models.DecimalField(
        max_digits=12, decimal_places=2, default=STARTING_BALANCE
    )
    base_currency = models.CharField(
        max_length=3, choices=CURRENCY_CHOICES, default="TRY"
    )
    is_active = models.BooleanField(default=True)
    is_system = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = BankAccountQuerySet.as_manager()

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"{self.account_number} ({self.base_currency})"

    def save(self, *args, **kwargs):
        if not self.account_number:
            self.account_number = generate_account_number()
        super().save(*args, **kwargs)
