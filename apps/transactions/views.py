from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DetailView, FormView, ListView, TemplateView

from apps.core.utils import build_balance_summary
from apps.transactions.forms import TransactionFilterForm, TransferForm
from apps.transactions.models import ExchangeRate, Transaction
from apps.transactions.services import TransactionService


class TransferView(LoginRequiredMixin, FormView):
    template_name = "transactions/transfer.html"
    form_class = TransferForm
    success_url = reverse_lazy("transactions:transfer")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["sender_account"] = self.request.user.profile.account
        return kwargs

    def form_valid(self, form):
        try:
            TransactionService.transfer(
                sender_account=self.request.user.profile.account,
                receiver_account=form.receiver_account,
                amount=form.cleaned_data["amount"],
                description=form.cleaned_data["description"],
            )
        except ValueError as exc:
            form.add_error(None, str(exc))
            return self.form_invalid(form)
        messages.success(self.request, "Transfer başarıyla tamamlandı.")
        return redirect(self.get_success_url())


class TransferConfirmView(LoginRequiredMixin, View):
    template_name = "transactions/partials/transfer_confirm.html"

    def post(self, request, *args, **kwargs):
        form = TransferForm(request.POST, sender_account=request.user.profile.account)
        if not form.is_valid():
            return render(
                request,
                self.template_name,
                {"form": form, "preview": None},
                status=400,
            )
        try:
            preview = TransactionService.preview_transfer(
                sender_account=request.user.profile.account,
                receiver_account=form.receiver_account,
                amount=form.cleaned_data["amount"],
            )
        except ValueError as exc:
            form.add_error(None, str(exc))
            return render(
                request,
                self.template_name,
                {"form": form, "preview": None},
                status=400,
            )
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "preview": preview,
                "receiver_account": form.receiver_account,
            },
        )


class TransactionHistoryView(LoginRequiredMixin, ListView):
    model = Transaction
    template_name = "transactions/history.html"
    context_object_name = "transactions"
    paginate_by = 20

    def get_queryset(self):
        account = self.request.user.profile.account
        queryset = (
            Transaction.objects.filter_for_account(account)
            .select_related("sender__profile__user", "receiver__profile__user")
            .order_by("-created_at")
        )
        self.filter_form = TransactionFilterForm(self.request.GET or None)
        if self.filter_form.is_valid():
            transaction_type = self.filter_form.cleaned_data.get("transaction_type")
            direction = self.filter_form.cleaned_data.get("direction")
            date_from = self.filter_form.cleaned_data.get("date_from")
            date_to = self.filter_form.cleaned_data.get("date_to")
            if transaction_type:
                queryset = queryset.filter(transaction_type=transaction_type)
            if direction == "incoming":
                queryset = queryset.filter(receiver=account)
            elif direction == "outgoing":
                queryset = queryset.filter(sender=account)
            if date_from:
                queryset = queryset.filter(created_at__date__gte=date_from)
            if date_to:
                queryset = queryset.filter(created_at__date__lte=date_to)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter_form
        context["account"] = self.request.user.profile.account
        return context


class TransactionAccessMixin(UserPassesTestMixin):
    def test_func(self):
        transaction = self.get_object()
        user = self.request.user
        if user.is_staff:
            return True
        account = user.profile.account
        return (
            transaction.sender_id == account.pk or transaction.receiver_id == account.pk
        )


class TransactionDetailView(LoginRequiredMixin, TransactionAccessMixin, DetailView):
    model = Transaction
    slug_field = "reference_code"
    slug_url_kwarg = "reference_code"
    template_name = "transactions/detail.html"
    context_object_name = "transaction_obj"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        account = self.request.user.profile.account
        transaction_obj = self.object
        if transaction_obj.sender_id == account.pk:
            counterparty = transaction_obj.receiver
            direction = "outgoing"
        else:
            counterparty = transaction_obj.sender
            direction = "incoming"
        context["counterparty"] = counterparty
        context["direction"] = direction
        return context


class BalanceWidgetView(LoginRequiredMixin, TemplateView):
    template_name = "transactions/partials/balance_widget.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["balance_summary"] = build_balance_summary(
            self.request.user.profile.account
        )
        return context


class RateWidgetView(LoginRequiredMixin, TemplateView):
    template_name = "transactions/partials/rate_widget.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["rates"] = ExchangeRate.objects.filter(is_active=True).order_by(
            "from_currency", "to_currency"
        )
        return context
