from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from django.utils.dateparse import parse_date
from collections import OrderedDict

from moma.models import Transaction
from moma.models.wallet import Wallet
from moma.models.transaction_category import TransactionCategory
from moma.constants.choices import INCOME_CATEGORY


class TransactionListView(LoginRequiredMixin, ListView):
    model = Transaction
    template_name = "moma/transaction_list.html"
    context_object_name = "transactions"
    paginate_by = 50

    def get_queryset(self):
        qs = super().get_queryset().select_related("wallet_id", "category_id")
        qs = qs.filter(user_id=self.request.user)

        params = self.request.GET
        wallet_id = params.get("wallet_id")
        category_id = params.get("category_id")
        income_category = params.get("income_category")
        q = params.get("q")
        date_from = params.get("date_from")
        date_to = params.get("date_to")

        if wallet_id:
            qs = qs.filter(wallet_id_id=wallet_id)
        if category_id:
            qs = qs.filter(category_id_id=category_id)
        if income_category:
            qs = qs.filter(income_category=income_category)
        if q:
            qs = qs.filter(transaction_name__icontains=q)
        if date_from:
            d = parse_date(date_from)
            if d:
                qs = qs.filter(transaction_date__date__gte=d)
        if date_to:
            d = parse_date(date_to)
            if d:
                qs = qs.filter(transaction_date__date__lte=d)

        return qs.order_by("-transaction_date", "-id")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx["filter_wallets"] = Wallet.objects.filter(user_id=user).only("id", "wallet_name")
        # Group categories into optgroups like create form
        groups = OrderedDict([
            ("収入", []),
            ("支出", []),
            ("振替", []),
            ("収入/支出", []),
            ("収入/振替", []),
            ("支出/振替", []),
            ("その他", []),
        ])
        def group_label(types):
            t = tuple(sorted((types or [])))
            if t == (0,):
                return "収入"
            if t == (1,):
                return "支出"
            if t == (2,):
                return "振替"
            if t == (0, 1):
                return "収入/支出"
            if t == (0, 2):
                return "収入/振替"
            if t == (1, 2):
                return "支出/振替"
            return "その他"
        for row in TransactionCategory.objects.all().values("id", "category_name", "category_type"):
            label = group_label(row.get("category_type"))
            groups[label].append({"id": row["id"], "name": row["category_name"]})
        ctx["filter_category_groups"] = [(label, items) for label, items in groups.items() if items]
        ctx["filter_income_choices"] = INCOME_CATEGORY
        ctx["current"] = {
            "wallet_id": self.request.GET.get("wallet_id", ""),
            "category_id": self.request.GET.get("category_id", ""),
            "income_category": self.request.GET.get("income_category", ""),
            "q": self.request.GET.get("q", ""),
            "date_from": self.request.GET.get("date_from", ""),
            "date_to": self.request.GET.get("date_to", ""),
        }
        return ctx
