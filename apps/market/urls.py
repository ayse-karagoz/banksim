from django.urls import path

from .views import (
    AddToCartView,
    CartView,
    CheckoutView,
    OrderDetailView,
    OrderHistoryView,
    ProductDetailView,
    ProductListView,
    RemoveFromCartView,
)

app_name = "market"

urlpatterns = [
    path("market/", ProductListView.as_view(), name="product_list"),
    path("market/<int:pk>/", ProductDetailView.as_view(), name="product_detail"),
    path("market/cart/", CartView.as_view(), name="cart"),
    path("market/cart/add/", AddToCartView.as_view(), name="add_to_cart"),
    path(
        "market/cart/remove/<int:pk>/",
        RemoveFromCartView.as_view(),
        name="remove_from_cart",
    ),
    path("market/checkout/", CheckoutView.as_view(), name="checkout"),
    path("market/orders/", OrderHistoryView.as_view(), name="order_history"),
    path("market/orders/<int:pk>/", OrderDetailView.as_view(), name="order_detail"),
]
