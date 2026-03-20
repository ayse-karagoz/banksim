from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views.generic import TemplateView

from apps.core.utils import build_balance_summary
from apps.market.models import Product
from apps.transactions.models import Transaction


class HomeView(TemplateView):
    template_name = "core/home.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return HttpResponseRedirect(reverse("core:dashboard"))
        return HttpResponseRedirect(reverse("login"))


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        account = self.request.user.profile.account
        context["account"] = account
        context["balance_summary"] = build_balance_summary(account)
        context["recent_transactions"] = (
            Transaction.objects.filter_for_account(account)
            .select_related(
                "sender__profile__user",
                "receiver__profile__user",
            )
            .order_by("-created_at")[:5]
        )
        context["featured_products"] = Product.objects.filter(
            is_available=True, stock__gt=0
        ).order_by("-created_at")[:4]
        return context
