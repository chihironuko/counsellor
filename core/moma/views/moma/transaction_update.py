from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.views.generic import UpdateView
from django.forms import DateTimeInput

from moma.forms.transaction import TransactionForm
from moma.models import Transaction
from moma.models.wallet import Wallet
from moma.models.transaction_category import TransactionCategory
import json


class TransactionUpdateView(LoginRequiredMixin, UpdateView):
    model = Transaction
    template_name = "moma/transaction_update.html"
    form_class = TransactionForm
    context_object_name = "transaction"

    def get_queryset(self):
        qs = super().get_queryset().select_related("wallet_id", "category_id")
        return qs.filter(user_id=self.request.user)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["wallet_id"].queryset = Wallet.objects.filter(user_id=self.request.user)
        form.fields["transaction_date"].widget = DateTimeInput(attrs={
            "type": "datetime-local"
        })
        form.fields["transaction_date"].input_formats = ["%Y-%m-%dT%H:%M"]
        if form.instance and form.instance.transaction_date:
            form.initial["transaction_date"] = form.instance.transaction_date.strftime("%Y-%m-%dT%H:%M")
        return form

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        meta = list(TransactionCategory.objects.values("id", "category_type"))
        ctx["categories_meta_json"] = json.dumps(meta, ensure_ascii=False)
        return ctx

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.user_id = self.request.user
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
