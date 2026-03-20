from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from apps.transactions.models import ExchangeRate, Transaction
from apps.transactions.services import TransactionService


def create_user(username: str, password: str, currency: str = "TRY") -> User:
    user = User.objects.create_user(username=username, password=password)
    account = user.profile.account
    account.base_currency = currency
    account.save(update_fields=["base_currency"])
    return user


class TransactionServiceTest(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.sender_user = create_user("sender", "secret123", "TRY")
        self.receiver_user = create_user("receiver", "secret123", "TRY")
        self.usd_user = create_user("usd", "secret123", "USD")
        ExchangeRate.objects.create(
            from_currency="TRY",
            to_currency="USD",
            rate=Decimal("0.031250"),
            is_active=True,
        )
        ExchangeRate.objects.create(
            from_currency="USD",
            to_currency="TRY",
            rate=Decimal("32.000000"),
            is_active=True,
        )

    def test_same_currency_transfer(self):
        transaction_obj = TransactionService.transfer(
            self.sender_user.profile.account,
            self.receiver_user.profile.account,
            Decimal("100.00"),
            "same currency",
        )

        self.sender_user.profile.account.refresh_from_db()
        self.receiver_user.profile.account.refresh_from_db()
        self.assertEqual(self.sender_user.profile.account.balance, Decimal("9900.00"))
        self.assertEqual(
            self.receiver_user.profile.account.balance, Decimal("10100.00")
        )
        self.assertIsNone(transaction_obj.applied_rate)
        self.assertEqual(transaction_obj.received_amount, Decimal("100.00"))

    def test_cross_currency_try_to_usd(self):
        transaction_obj = TransactionService.transfer(
            self.sender_user.profile.account,
            self.usd_user.profile.account,
            Decimal("320.00"),
            "fx transfer",
        )

        self.sender_user.profile.account.refresh_from_db()
        self.usd_user.profile.account.refresh_from_db()
        self.assertEqual(self.sender_user.profile.account.balance, Decimal("9680.00"))
        self.assertEqual(self.usd_user.profile.account.balance, Decimal("10010.00"))
        self.assertEqual(transaction_obj.applied_rate, Decimal("0.031250"))
        self.assertEqual(transaction_obj.received_amount, Decimal("10.00"))

    def test_insufficient_balance_raises_error(self):
        with self.assertRaisesMessage(ValueError, "Yetersiz bakiye."):
            TransactionService.transfer(
                self.sender_user.profile.account,
                self.receiver_user.profile.account,
                Decimal("20000.00"),
            )

    def test_no_active_rate_raises_error(self):
        ExchangeRate.objects.filter(from_currency="TRY", to_currency="USD").update(
            is_active=False
        )
        with self.assertRaisesMessage(ValueError, "aktif kur bulunamadı"):
            TransactionService.transfer(
                self.sender_user.profile.account,
                self.usd_user.profile.account,
                Decimal("100.00"),
            )

    def test_atomicity_rolls_back_on_create_failure(self):
        sender_account = self.sender_user.profile.account
        receiver_account = self.receiver_user.profile.account

        with patch(
            "apps.transactions.services.Transaction.objects.create"
        ) as create_mock:
            create_mock.side_effect = RuntimeError("db failure")
            with self.assertRaises(RuntimeError):
                TransactionService.transfer(
                    sender_account,
                    receiver_account,
                    Decimal("50.00"),
                )

        sender_account.refresh_from_db()
        receiver_account.refresh_from_db()
        self.assertEqual(sender_account.balance, Decimal("10000.00"))
        self.assertEqual(receiver_account.balance, Decimal("10000.00"))
        self.assertEqual(Transaction.objects.count(), 0)

    def test_applied_rate_snapshot_saved(self):
        transaction_obj = TransactionService.transfer(
            self.usd_user.profile.account,
            self.sender_user.profile.account,
            Decimal("10.00"),
        )

        self.assertEqual(transaction_obj.applied_rate, Decimal("32.000000"))
        self.assertEqual(transaction_obj.received_amount, Decimal("320.00"))


class TransactionViewTest(TestCase):
    def setUp(self):
        self.sender = create_user("senderview", "secret123", "TRY")
        self.receiver = create_user("receiverview", "secret123", "USD")
        ExchangeRate.objects.create(
            from_currency="TRY",
            to_currency="USD",
            rate=Decimal("0.031250"),
            is_active=True,
        )

    def test_transfer_confirm_returns_preview(self):
        self.client.login(username="senderview", password="secret123")
        response = self.client.post(
            reverse("transactions:transfer_confirm"),
            data={
                "recipient_account_number": (
                    self.receiver.profile.account.account_number
                ),
                "amount": "320.00",
                "description": "preview",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alicinin alacagi")
        self.assertContains(response, "10,00 USD")

    def test_transaction_detail_blocks_unrelated_user(self):
        transaction_obj = TransactionService.transfer(
            self.sender.profile.account,
            self.receiver.profile.account,
            Decimal("320.00"),
        )
        create_user("stranger", "secret123", "TRY")
        self.client.login(username="stranger", password="secret123")

        response = self.client.get(
            reverse(
                "transactions:detail",
                kwargs={"reference_code": transaction_obj.reference_code},
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_history_filters_outgoing_transactions(self):
        TransactionService.transfer(
            self.sender.profile.account,
            self.receiver.profile.account,
            Decimal("320.00"),
        )
        self.client.login(username="senderview", password="secret123")

        response = self.client.get(
            reverse("transactions:history"),
            data={"direction": "outgoing"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["transactions"]), 1)
