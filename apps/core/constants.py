from decimal import Decimal

CURRENCY_CHOICES = (
    ("TRY", "Turkish Lira"),
    ("USD", "US Dollar"),
)

CURRENCY_SYMBOLS = {
    "TRY": "TL",
    "USD": "$",
}

MIN_TRANSFER_AMOUNT = Decimal("1.00")
STARTING_BALANCE = Decimal("10000.00")
