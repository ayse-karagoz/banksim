from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction

from apps.accounts.models import BankAccount
from apps.core.constants import MIN_TRANSFER_AMOUNT
from apps.transactions.models import ExchangeRate, Transaction


class TransactionService:
    @staticmethod
    def get_active_rate(from_currency: str, to_currency: str) -> Decimal | None:
        """Return the active directed rate for the requested currency pair."""
        rate = (
            ExchangeRate.objects.filter(
                from_currency=from_currency,
                to_currency=to_currency,
                is_active=True,
            )
            .order_by("-updated_at")
            .first()
        )
        return rate.rate if rate else None

    @staticmethod
    def convert_amount(amount: Decimal, rate: Decimal) -> Decimal:
        """Convert a monetary amount using two-decimal rounding."""
        return (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @classmethod
    def preview_transfer(
        cls,
        sender_account: BankAccount,
        receiver_account: BankAccount,
        amount: Decimal,
    ) -> dict[str, Decimal | str | None]:
        """Build a transfer preview without mutating account balances."""
        if amount < MIN_TRANSFER_AMOUNT:
            raise ValueError("Minimum transfer tutarı 1.00 olmalıdır.")
        applied_rate = None
        received_amount = amount
        if sender_account.base_currency != receiver_account.base_currency:
            rate = cls.get_active_rate(
                sender_account.base_currency, receiver_account.base_currency
            )
            if rate is None:
                raise ValueError(
                    f"{sender_account.base_currency} -> "
                    f"{receiver_account.base_currency} için aktif kur bulunamadı."
                )
            applied_rate = rate
            received_amount = cls.convert_amount(amount, rate)
        return {
            "amount": amount,
            "received_amount": received_amount,
            "applied_rate": applied_rate,
            "sender_currency": sender_account.base_currency,
            "receiver_currency": receiver_account.base_currency,
        }

    @classmethod
    @transaction.atomic
    def transfer(
        cls,
        sender_account: BankAccount,
        receiver_account: BankAccount,
        amount: Decimal,
        description: str = "",
        transaction_type: str = Transaction.TYPE_TRANSFER,
    ) -> Transaction:
        """Transfer funds atomically and persist the resulting transaction."""
        if amount < MIN_TRANSFER_AMOUNT:
            raise ValueError("Minimum transfer tutarı 1.00 olmalıdır.")
        if sender_account.pk == receiver_account.pk:
            raise ValueError("Kendi hesabınıza transfer yapamazsınız.")

        locked_accounts = {
            account.pk: account
            for account in BankAccount.objects.select_for_update()
            .select_related("profile__user")
            .filter(pk__in=[sender_account.pk, receiver_account.pk])
            .order_by("pk")
        }
        sender = locked_accounts[sender_account.pk]
        receiver = locked_accounts[receiver_account.pk]

        if not sender.is_active or not receiver.is_active:
            raise ValueError("Hesap aktif değil.")
        if sender.balance < amount:
            raise ValueError("Yetersiz bakiye.")

        preview = cls.preview_transfer(sender, receiver, amount)
        sender.balance -= amount
        receiver.balance += preview["received_amount"]
        sender.save(update_fields=["balance"])
        receiver.save(update_fields=["balance"])

        return Transaction.objects.create(
            sender=sender,
            receiver=receiver,
            amount=amount,
            received_amount=preview["received_amount"],
            sender_currency=sender.base_currency,
            receiver_currency=receiver.base_currency,
            applied_rate=preview["applied_rate"],
            transaction_type=transaction_type,
            status=Transaction.STATUS_SUCCESS,
            description=description,
        )
