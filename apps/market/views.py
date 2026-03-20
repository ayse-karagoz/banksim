from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import DetailView, ListView, TemplateView

from apps.market.forms import CartAddForm
from apps.market.models import Order, Product
from apps.market.services import CartService, MarketCheckoutService


class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = "market/product_list.html"
    context_object_name = "products"

    def get_queryset(self):
        return Product.objects.filter(is_available=True).order_by("name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cart"] = CartService.build_cart_context(
            CartService.get_cart(self.request)
        )
        context["cart_form"] = CartAddForm()
        return context


class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product
    template_name = "market/product_detail.html"
    context_object_name = "product"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cart_form"] = CartAddForm()
        return context


class CartView(LoginRequiredMixin, TemplateView):
    template_name = "market/cart.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cart"] = CartService.build_cart_context(
            CartService.get_cart(self.request)
        )
        return context


class AddToCartView(LoginRequiredMixin, View):
    template_name = "market/partials/cart_summary.html"

    def post(self, request, *args, **kwargs):
        product = get_object_or_404(Product, pk=request.POST.get("product_id"))
        form = CartAddForm(request.POST)
        if not form.is_valid():
            messages.error(request, "Gecerli bir adet girin.")
            cart_context = CartService.build_cart_context(CartService.get_cart(request))
            return render(
                request, self.template_name, {"cart": cart_context}, status=400
            )
        try:
            CartService.add_item(request, product, form.cleaned_data["quantity"])
            messages.success(request, f"{product.name} sepete eklendi.")
        except ValueError as exc:
            messages.error(request, str(exc))
            cart_context = CartService.build_cart_context(CartService.get_cart(request))
            return render(
                request, self.template_name, {"cart": cart_context}, status=400
            )
        cart_context = CartService.build_cart_context(CartService.get_cart(request))
        return render(request, self.template_name, {"cart": cart_context})


class RemoveFromCartView(LoginRequiredMixin, View):
    template_name = "market/partials/cart_summary.html"

    def post(self, request, *args, **kwargs):
        CartService.remove_item(request, kwargs["pk"])
        messages.success(request, "Urun sepetten cikarildi.")
        cart_context = CartService.build_cart_context(CartService.get_cart(request))
        return render(request, self.template_name, {"cart": cart_context})


class CheckoutView(LoginRequiredMixin, TemplateView):
    template_name = "market/checkout.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cart"] = CartService.build_cart_context(
            CartService.get_cart(self.request)
        )
        return context

    def post(self, request, *args, **kwargs):
        cart = CartService.get_cart(request)
        try:
            order = MarketCheckoutService.checkout(request.user.profile.account, cart)
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("market:checkout")
        CartService.clear(request)
        messages.success(request, "Siparisiniz tamamlandi.")
        return redirect("market:order_detail", pk=order.pk)


class OrderHistoryView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "market/order_history.html"
    context_object_name = "orders"

    def get_queryset(self):
        return (
            Order.objects.filter(buyer=self.request.user.profile.account)
            .select_related("transaction")
            .prefetch_related("items__product")
        )


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = "market/order_detail.html"
    context_object_name = "order"

    def get_queryset(self):
        return (
            Order.objects.filter(buyer=self.request.user.profile.account)
            .select_related("transaction")
            .prefetch_related("items__product")
        )
