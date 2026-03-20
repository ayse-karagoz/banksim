from django import forms

from apps.accounts.models import BankAccount
from apps.core.constants import MIN_TRANSFER_AMOUNT
from apps.transactions.models import Transaction


class TransferForm(forms.Form):
    recipient_account_number = forms.CharField(max_length=20, label="Alıcı hesap no")
    amount = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=MIN_TRANSFER_AMOUNT,
        label="Tutar",
    )
    description = forms.CharField(max_length=255, required=False, label="Açıklama")

    def __init__(self, *args, sender_account=None, **kwargs):
        self.sender_account = sender_account
        self.receiver_account = None
        super().__init__(*args, **kwargs)

    def clean_recipient_account_number(self):
        account_number = self.cleaned_data["recipient_account_number"].strip()
        try:
            receiver = (
                BankAccount.objects.user_visible()
                .select_related("profile__user")
                .get(account_number=account_number)
            )
        except BankAccount.DoesNotExist as exc:
            raise forms.ValidationError("Bu hesap numarası bulunamadı.") from exc
        if self.sender_account and receiver.pk == self.sender_account.pk:
            raise forms.ValidationError("Kendi hesabınıza transfer yapamazsınız.")
        self.receiver_account = receiver
        return account_number


class TransactionFilterForm(forms.Form):
    transaction_type = forms.ChoiceField(
        choices=[("", "Tümü"), *Transaction.TYPE_CHOICES], required=False
    )
    direction = forms.ChoiceField(
        choices=[("", "Tümü"), ("incoming", "Gelen"), ("outgoing", "Giden")],
        required=False,
    )
    date_from = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
    date_to = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
