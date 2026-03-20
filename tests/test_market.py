from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import BankAccount
from apps.market.models import Order, Product
from apps.market.services import CartService, MarketCheckoutService
from apps.transactions.models import ExchangeRate, Transaction


def create_user(username: str, password: str, currency: str = "TRY") -> User:
    user = User.objects.create_user(username=username, password=password)
    account = user.profile.account
    account.base_currency = currency
    account.save(update_fields=["base_currency"])
    return user


class CartServiceTest(TestCase):
    def setUp(self):
        self.try_product = Product.objects.create(
            name="TRY Product",
            price=Decimal("10.00"),
            currency="TRY",
            stock=5,
        )
        self.usd_product = Product.objects.create(
            name="USD Product",
            price=Decimal("5.00"),
            currency="USD",
            stock=5,
        )

    def test_cart_rejects_mixed_currency(self):
        session = self.client.session
        request = type("Request", (), {"session": session})()

        CartService.add_item(request, self.try_product, 1)
        with self.assertRaisesMessage(ValueError, "farkli para biriminde"):
            CartService.add_item(request, self.usd_product, 1)


class MarketCheckoutTest(TestCase):
    def setUp(self):
        self.try_buyer = create_user("trybuyer", "secret123", "TRY")
        self.usd_buyer = create_user("usdbuyer", "secret123", "USD")
        self.try_product = Product.objects.create(
            name="Notebook",
            price=Decimal("150.00"),
            currency="TRY",
            stock=4,
        )
        self.usd_product = Product.objects.create(
            name="Dollar Mug",
            price=Decimal("10.00"),
            currency="USD",
            stock=3,
        )
        ExchangeRate.objects.create(
            from_currency="USD",
            to_currency="TRY",
            rate=Decimal("32.300000"),
            is_active=True,
        )
        ExchangeRate.objects.create(
            from_currency="TRY",
            to_currency="USD",
            rate=Decimal("0.030960"),
            is_active=True,
        )

    def test_same_currency_checkout_updates_order_stock_and_balance(self):
        order = MarketCheckoutService.checkout(
            self.try_buyer.profile.account,
            {"currency": "TRY", "items": {str(self.try_product.pk): 2}},
        )

        self.try_buyer.profile.account.refresh_from_db()
        merchant = BankAccount.objects.get(is_system=True, base_currency="TRY")
        merchant.refresh_from_db()
        self.try_product.refresh_from_db()
        self.assertEqual(order.status, Order.STATUS_PAID)
        self.assertEqual(order.total_amount, Decimal("300.00"))
        self.assertEqual(self.try_buyer.profile.account.balance, Decimal("9700.00"))
        self.assertEqual(merchant.balance, Decimal("10300.00"))
        self.assertEqual(self.try_product.stock, 2)
        self.assertEqual(order.transaction.transaction_type, Transaction.TYPE_PURCHASE)

    def test_cross_currency_checkout_uses_system_account_and_rate(self):
        product = Product.objects.create(
            name="FX Item",
            price=Decimal("323.00"),
            currency="TRY",
            stock=1,
        )

        order = MarketCheckoutService.checkout(
            self.usd_buyer.profile.account,
            {"currency": "TRY", "items": {str(product.pk): 1}},
        )

        self.usd_buyer.profile.account.refresh_from_db()
        merchant = BankAccount.objects.get(is_system=True, base_currency="TRY")
        self.assertEqual(order.total_amount, Decimal("323.00"))
        self.assertEqual(order.transaction.amount, Decimal("10.00"))
        self.assertEqual(order.transaction.received_amount, Decimal("323.00"))
        self.assertEqual(order.transaction.applied_rate, Decimal("32.300000"))
        self.assertEqual(self.usd_buyer.profile.account.balance, Decimal("9990.00"))
        self.assertEqual(order.transaction.receiver, merchant)

    def test_checkout_rolls_back_when_stock_is_insufficient(self):
        with self.assertRaisesMessage(ValueError, "yeterli stok yok"):
            MarketCheckoutService.checkout(
                self.try_buyer.profile.account,
                {"currency": "TRY", "items": {str(self.try_product.pk): 99}},
            )

        self.try_buyer.profile.account.refresh_from_db()
        self.assertEqual(self.try_buyer.profile.account.balance, Decimal("10000.00"))
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(
            Transaction.objects.filter(transaction_type="PURCHASE").count(), 0
        )

    def test_add_to_cart_view_updates_session(self):
        self.client.login(username="trybuyer", password="secret123")
        response = self.client.post(
            reverse("market:add_to_cart"),
            data={"product_id": self.try_product.pk, "quantity": 1},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Checkout")
        self.assertEqual(self.client.session["market_cart"]["currency"], "TRY")
