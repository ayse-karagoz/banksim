from django.contrib.auth.models import User
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from apps.accounts.models import BankAccount, UserProfile
from apps.accounts.services import AccountService


@receiver(post_save, sender=User)
def create_profile_and_account(sender, instance, created, **kwargs):
    if not created:
        return
    profile = UserProfile.objects.create(user=instance)
    BankAccount.objects.create(profile=profile)


@receiver(post_migrate)
def create_system_accounts(sender, **kwargs):
    if sender.name != "apps.accounts":
        return
    AccountService.ensure_system_accounts()
