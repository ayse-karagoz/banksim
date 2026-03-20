from django.contrib import admin

from apps.transactions.models import ExchangeRate, Transaction


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ("from_currency", "to_currency", "rate", "is_active", "updated_at")
    list_filter = ("from_currency", "to_currency", "is_active")


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "reference_code",
        "transaction_type",
        "sender",
        "receiver",
        "amount",
        "received_amount",
        "status",
        "created_at",
    )
    list_filter = ("transaction_type", "status", "sender_currency", "receiver_currency")
    readonly_fields = ("reference_code", "created_at")
    search_fields = (
        "reference_code",
        "sender__account_number",
        "receiver__account_number",
    )
