from django.contrib.auth.models import User
from django.db import transaction

from apps.accounts.constants import SYSTEM_USERNAME_PREFIX
from apps.accounts.models import BankAccount, UserProfile


class AccountService:
    @staticmethod
    @transaction.atomic
    def register_user(cleaned_data: dict) -> User:
        """Create a user and apply the requested account currency."""
        user = User.objects.create_user(
            username=cleaned_data["username"],
            password=cleaned_data["password1"],
            email=cleaned_data.get("email", ""),
            first_name=cleaned_data.get("first_name", ""),
            last_name=cleaned_data.get("last_name", ""),
        )
        account = user.profile.account
        account.base_currency = cleaned_data["base_currency"]
        account.save(update_fields=["base_currency"])
        return user

    @staticmethod
    @transaction.atomic
    def ensure_system_accounts() -> None:
        """Create hidden merchant accounts for each supported currency."""
        for currency in ("TRY", "USD"):
            username = f"{SYSTEM_USERNAME_PREFIX}-{currency.lower()}"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"{username}@banksim.local",
                    "first_name": "System",
                    "last_name": currency,
                    "is_active": False,
                },
            )
            if created:
                user.set_unusable_password()
                user.save(update_fields=["password"])
            profile, _ = UserProfile.objects.get_or_create(user=user)
            account, _ = BankAccount.objects.get_or_create(
                profile=profile,
                defaults={"base_currency": currency, "is_system": True},
            )
            changed_fields = []
            if account.base_currency != currency:
                account.base_currency = currency
                changed_fields.append("base_currency")
            if not account.is_system:
                account.is_system = True
                changed_fields.append("is_system")
            if changed_fields:
                account.save(update_fields=changed_fields)
