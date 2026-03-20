from decimal import ROUND_HALF_UP, Decimal

from django.db import ProgrammingError
from django.db.utils import OperationalError

from apps.core.constants import CURRENCY_SYMBOLS


def quantize_money(amount: Decimal) -> Decimal:
    """Return a money value rounded to two decimal places."""
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_other_currency(currency: str) -> str | None:
    """Return the alternative supported currency for a given account currency."""
    supported = {"TRY", "USD"}
    remaining = supported.difference({currency})
    return next(iter(remaining), None)


def build_balance_summary(account) -> dict[str, object]:
    """Build a dual-currency summary for dashboard and widget rendering."""
    from apps.transactions.models import ExchangeRate

    summary = {
        "account_number": account.account_number,
        "base_balance": account.balance,
        "base_currency": account.base_currency,
        "base_symbol": CURRENCY_SYMBOLS.get(
            account.base_currency, account.base_currency
        ),
        "converted_balance": None,
        "converted_currency": None,
        "converted_symbol": None,
        "applied_rate": None,
        "rate_label": None,
    }
    other_currency = get_other_currency(account.base_currency)
    if not other_currency:
        return summary
    try:
        rate = (
            ExchangeRate.objects.filter(
                from_currency=account.base_currency,
                to_currency=other_currency,
                is_active=True,
            )
            .order_by("-updated_at")
            .first()
        )
    except (OperationalError, ProgrammingError):
        return summary
    if not rate:
        return summary
    summary["converted_balance"] = quantize_money(account.balance * rate.rate)
    summary["converted_currency"] = other_currency
    summary["converted_symbol"] = CURRENCY_SYMBOLS.get(other_currency, other_currency)
    summary["applied_rate"] = rate.rate
    inverse_rate = quantize_money(Decimal("1") / rate.rate)
    summary["rate_label"] = (
        f"1 {other_currency} = {inverse_rate} {account.base_currency}"
        if other_currency == "USD" and account.base_currency == "TRY"
        else f"1 {account.base_currency} = {rate.rate} {other_currency}"
    )
    return summary
