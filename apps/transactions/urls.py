from django.urls import path

from .views import (
    BalanceWidgetView,
    RateWidgetView,
    TransactionDetailView,
    TransactionHistoryView,
    TransferConfirmView,
    TransferView,
)

app_name = "transactions"

urlpatterns = [
    path("transfer/", TransferView.as_view(), name="transfer"),
    path("transfer/confirm/", TransferConfirmView.as_view(), name="transfer_confirm"),
    path("transactions/", TransactionHistoryView.as_view(), name="history"),
    path(
        "transactions/<uuid:reference_code>/",
        TransactionDetailView.as_view(),
        name="detail",
    ),
    path("api/balance/", BalanceWidgetView.as_view(), name="balance_widget"),
    path("api/rate/", RateWidgetView.as_view(), name="rate_widget"),
]
