from django.db import ProgrammingError
from django.db.utils import OperationalError


def active_rates(request):
    """Expose active exchange rates to templates."""
    from apps.transactions.models import ExchangeRate

    try:
        rates = ExchangeRate.objects.filter(is_active=True).order_by(
            "from_currency", "to_currency"
        )
    except (OperationalError, ProgrammingError):
        rates = []
    return {"rates": rates}
