from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import DetailView

from moma.models import Transaction


class TransactionDetailView(LoginRequiredMixin, DetailView):
    model = Transaction
    template_name = "moma/transaction_detail.html"
    context_object_name = "tx"

    def get_queryset(self):
        qs = super().get_queryset().select_related("wallet_id", "category_id")
        return qs.filter(user_id=self.request.user)

