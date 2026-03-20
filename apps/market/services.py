from decimal import ROUND_UP, Decimal

from django.db import transaction

from apps.accounts.models import BankAccount
from apps.core.utils import quantize_money
from apps.market.constants import CART_SESSION_KEY
from apps.market.models import Order, OrderItem, Product
from apps.transactions.models import Transaction
from apps.transactions.services import TransactionService


class CartService:
    @staticmethod
    def get_cart(request) -> dict:
        """Return the current cart from the session."""
        return request.session.get(CART_SESSION_KEY, {"currency": "", "items": {}})

    @staticmethod
    def save_cart(request, cart: dict) -> None:
        """Persist the cart in the current session."""
        request.session[CART_SESSION_KEY] = cart
        request.session.modified = True

    @classmethod
    def add_item(cls, request, product: Product, quantity: int) -> dict:
        """Add an item to the session cart while enforcing single-currency rules."""
        cart = cls.get_cart(request)
        if cart["currency"] and cart["currency"] != product.currency:
            raise ValueError("Sepete farkli para biriminde urun eklenemez.")
        existing_quantity = int(cart["items"].get(str(product.pk), 0))
        if existing_quantity + quantity > product.stock:
            raise ValueError("Stokta yeterli urun yok.")
        cart["currency"] = product.currency
        cart["items"][str(product.pk)] = existing_quantity + quantity
        cls.save_cart(request, cart)
        return cart

    @classmethod
    def remove_item(cls, request, product_id: int) -> dict:
        """Remove a product from the session cart."""
        cart = cls.get_cart(request)
        cart["items"].pop(str(product_id), None)
        if not cart["items"]:
            cart["currency"] = ""
        cls.save_cart(request, cart)
        return cart

    @classmethod
    def clear(cls, request) -> None:
        """Clear the session cart."""
        cls.save_cart(request, {"currency": "", "items": {}})

    @classmethod
    def build_cart_context(cls, cart: dict) -> dict:
        """Resolve session items into product rows with totals."""
        product_ids = [int(product_id) for product_id in cart["items"].keys()]
        products = {
            product.pk: product
            for product in Product.objects.filter(pk__in=product_ids)
        }
        items = []
        total_amount = Decimal("0.00")
        for product_id, quantity in cart["items"].items():
            product = products.get(int(product_id))
            if not product:
                continue
            line_total = quantize_money(product.price * quantity)
            total_amount += line_total
            items.append(
                {
                    "product": product,
                    "quantity": quantity,
                    "line_total": line_total,
                }
            )
        return {
            "items": items,
            "currency": cart.get("currency", ""),
            "total_amount": quantize_money(total_amount),
            "is_empty": not items,
        }


class MarketCheckoutService:
    @staticmethod
    def _quantize_sender_amount(amount: Decimal) -> Decimal:
        return amount.quantize(Decimal("0.01"), rounding=ROUND_UP)

    @classmethod
    @transaction.atomic
    def checkout(cls, buyer_account: BankAccount, cart: dict) -> Order:
        """Create a paid order, update stock, and transfer funds atomically."""
        items = cart.get("items", {})
        currency = cart.get("currency")
        if not items or not currency:
            raise ValueError("Sepet bos.")

        locked_products = {
            product.pk: product
            for product in Product.objects.select_for_update().filter(
                pk__in=[int(product_id) for product_id in items.keys()],
                is_available=True,
            )
        }
        if len(locked_products) != len(items):
            raise ValueError("Sepetteki urunlerden biri kullanilamiyor.")

        merchant = (
            BankAccount.objects.select_for_update()
            .filter(is_system=True, base_currency=currency, is_active=True)
            .first()
        )
        if not merchant:
            raise ValueError("Sistem tahsilat hesabi bulunamadi.")

        buyer = BankAccount.objects.select_for_update().get(pk=buyer_account.pk)
        total_amount = Decimal("0.00")
        order_items = []
        for product_id, quantity in items.items():
            product = locked_products[int(product_id)]
            if product.currency != currency:
                raise ValueError("Sepet tek para biriminden olusmalidir.")
            if quantity > product.stock:
                raise ValueError(f"{product.name} icin yeterli stok yok.")
            line_total = quantize_money(product.price * quantity)
            total_amount += line_total
            order_items.append((product, quantity, product.price))

        total_amount = quantize_money(total_amount)
        applied_rate = None
        sender_amount = total_amount
        if buyer.base_currency != currency:
            rate = TransactionService.get_active_rate(buyer.base_currency, currency)
            if rate is None:
                raise ValueError(
                    f"{buyer.base_currency} -> {currency} icin aktif kur bulunamadi."
                )
            applied_rate = rate
            sender_amount = cls._quantize_sender_amount(total_amount / rate)

        if buyer.balance < sender_amount:
            raise ValueError("Yetersiz bakiye.")

        buyer.balance -= sender_amount
        merchant.balance += total_amount
        buyer.save(update_fields=["balance"])
        merchant.save(update_fields=["balance"])

        transaction_obj = Transaction.objects.create(
            sender=buyer,
            receiver=merchant,
            amount=sender_amount,
            received_amount=total_amount,
            sender_currency=buyer.base_currency,
            receiver_currency=merchant.base_currency,
            applied_rate=applied_rate,
            transaction_type=Transaction.TYPE_PURCHASE,
            status=Transaction.STATUS_SUCCESS,
            description="Market checkout",
        )

        order = Order.objects.create(
            buyer=buyer,
            total_amount=total_amount,
            currency=currency,
            status=Order.STATUS_PAID,
            transaction=transaction_obj,
        )
        for product, quantity, unit_price in order_items:
            product.stock -= quantity
            product.save(update_fields=["stock"])
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                unit_price=unit_price,
                currency=currency,
            )
        return order
