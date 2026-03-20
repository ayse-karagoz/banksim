from django.contrib import admin

from apps.accounts.models import BankAccount, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "created_at")
    search_fields = ("user__username", "user__email", "phone")


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = (
        "account_number",
        "profile",
        "base_currency",
        "balance",
        "is_active",
        "is_system",
    )
    list_filter = ("base_currency", "is_active", "is_system")
    search_fields = (
        "account_number",
        "profile__user__username",
        "profile__user__email",
    )
