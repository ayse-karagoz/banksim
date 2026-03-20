import uuid

from django.db import models

from apps.accounts.models import BankAccount
from apps.core.constants import CURRENCY_CHOICES


class ExchangeRate(models.Model):
    from_currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    to_currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    rate = models.DecimalField(max_digits=12, decimal_places=6)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["from_currency", "to_currency"],
                name="unique_exchange_rate_pair",
            )
        ]
        ordering = ["from_currency", "to_currency"]

    def __str__(self) -> str:
        return f"{self.from_currency}->{self.to_currency}: {self.rate}"


class TransactionQuerySet(models.QuerySet):
    def filter_for_account(self, account: BankAccount):
        return self.filter(models.Q(sender=account) | models.Q(receiver=account))


class Transaction(models.Model):
    TYPE_TRANSFER = "TRANSFER"
    TYPE_PURCHASE = "PURCHASE"
    TYPE_DEPOSIT = "DEPOSIT"

    STATUS_PENDING = "PENDING"
    STATUS_SUCCESS = "SUCCESS"
    STATUS_FAILED = "FAILED"

    TYPE_CHOICES = [
        (TYPE_TRANSFER, "Transfer"),
        (TYPE_PURCHASE, "Purchase"),
        (TYPE_DEPOSIT, "Deposit"),
    ]
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_SUCCESS, "Success"),
        (STATUS_FAILED, "Failed"),
    ]

    sender = models.ForeignKey(
        BankAccount, related_name="sent_transactions", on_delete=models.PROTECT
    )
    receiver = models.ForeignKey(
        BankAccount, related_name="received_transactions", on_delete=models.PROTECT
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    received_amount = models.DecimalField(max_digits=12, decimal_places=2)
    sender_currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    receiver_currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    applied_rate = models.DecimalField(
        max_digits=12, decimal_places=6, null=True, blank=True
    )
    transaction_type = models.CharField(
        max_length=20, choices=TYPE_CHOICES, default=TYPE_TRANSFER
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING
    )
    description = models.CharField(max_length=255, blank=True)
    reference_code = models.UUIDField(default=uuid.uuid4, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TransactionQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.reference_code} - {self.transaction_type}"
