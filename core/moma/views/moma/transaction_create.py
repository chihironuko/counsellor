from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView
from django.urls import reverse
from django.forms import DateTimeInput
from moma.forms.transaction import TransactionForm

from moma.models import Transaction
from moma.models.wallet import Wallet
from moma.models.transaction_category import TransactionCategory
import json


class TransactionCreateView(LoginRequiredMixin, CreateView):
    model = Transaction
    template_name = "moma/transaction_form.html"
    form_class = TransactionForm

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Limit wallet choices to current user's wallets
        form.fields["wallet_id"].queryset = Wallet.objects.filter(user_id=self.request.user)
        # Use browser calendar/time picker
        form.fields["transaction_date"].widget = DateTimeInput(attrs={
            "type": "datetime-local"
        })
        form.fields["transaction_date"].input_formats = ["%Y-%m-%dT%H:%M"]
        return form

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        meta = list(TransactionCategory.objects.values("id", "category_type"))
        ctx["categories_meta_json"] = json.dumps(meta, ensure_ascii=False)
        return ctx

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.user_id = self.request.user
        # Compute account balance from wallet balance and delta
        wallet = form.cleaned_data.get("wallet_id")
        base_balance = getattr(wallet, "wallet_balance", 0) if wallet else 0
        deposit = form.cleaned_data.get("deposit_amount") or 0
        withdrawal = form.cleaned_data.get("withdrawal_amount") or 0
        obj.account_balance = int(base_balance) + int(deposit) - int(withdrawal)
        obj.save()
        self.object = obj
        return super().form_valid(form)

    def get_success_url(self):
        try:
            return reverse("transaction_detail", kwargs={"pk": self.object.pk})
        except Exception:
            return reverse("transaction_list")
