from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from datetime import datetime, date
from collections import defaultdict
import calendar

from moma.models import Transaction
from moma.models.wallet import Wallet

# Create your views here.
class topView(LoginRequiredMixin, TemplateView):
        login_url = None  # use settings.LOGIN_URL
        template_name = "moma/top.html"

        def _parse_month(self, month_str):
            # month_str: 'YYYY-MM'
            try:
                return datetime.strptime(month_str, "%Y-%m").date().replace(day=1)
            except Exception:
                now = timezone.localdate()
                return now.replace(day=1)

        def _month_bounds(self, first_day: date):
            # returns (first_day, last_day)
            _, last = calendar.monthrange(first_day.year, first_day.month)
            return first_day, first_day.replace(day=last)

        def _shift_month(self, first_day: date, delta: int):
            # delta: +/- months
            y = first_day.year + (first_day.month - 1 + delta) // 12
            m = (first_day.month - 1 + delta) % 12 + 1
            d = 1
            return date(y, m, d)

        def get_context_data(self, **kwargs):
            ctx = super().get_context_data(**kwargs)

            # Target month
            month_param = self.request.GET.get("month")
            if month_param:
                first = self._parse_month(month_param)
            else:
                first = timezone.localdate().replace(day=1)
            first_day, last_day = self._month_bounds(first)

            # Base queryset for month
            qs = (
                Transaction.objects
                .select_related("wallet_id", "category_id")
                .filter(
                    user_id=self.request.user,
                    transaction_date__date__gte=first_day,
                    transaction_date__date__lte=last_day,
                )
                .order_by("-transaction_date", "-id")
            )

            transactions = list(qs)

            def is_transfer(tx):
                cat = getattr(tx, "category_id", None)
                types = getattr(cat, "category_type", None) or []
                try:
                    return 2 in types
                except TypeError:
                    return False

            filtered = [tx for tx in transactions if not is_transfer(tx)]

            income_by_category = defaultdict(int)
            expense_by_category = defaultdict(int)
            total_income = 0
            total_expense = 0

            for tx in filtered:
                label = tx.category_id.category_name if tx.category_id else "未分類"

                deposit = tx.deposit_amount or 0
                if deposit:
                    amount = int(deposit)
                    income_by_category[label] += amount
                    total_income += amount

                withdrawal = tx.withdrawal_amount or 0
                if withdrawal:
                    amount = int(withdrawal)
                    expense_by_category[label] += amount
                    total_expense += amount

            net_total = total_income - total_expense

            def sort_items(mapping):
                return [
                    (label, value)
                    for label, value in sorted(mapping.items(), key=lambda item: item[0])
                    if value > 0
                ]

            expense_items = sort_items(expense_by_category)
            income_items = sort_items(income_by_category)

            chart_labels = [label for label, _ in expense_items]
            chart_values = [value for _, value in expense_items]
            income_chart_labels = [label for label, _ in income_items]
            income_chart_values = [value for _, value in income_items]

            # Month navigation helpers
            prev_first = self._shift_month(first, -1)
            next_first = self._shift_month(first, +1)

            ctx.update({
                "target_month_first": first_day,
                "target_month_label": f"{first_day.year}年{first_day.month}月",
                "month_param": first_day.strftime("%Y-%m"),
                "prev_month_param": prev_first.strftime("%Y-%m"),
                "next_month_param": next_first.strftime("%Y-%m"),

                "total_income": total_income,
                "total_expense": total_expense,
                "net_total": net_total,

                "month_transactions": transactions,
                "chart_labels": chart_labels,
                "chart_values": chart_values,
                "income_chart_labels": income_chart_labels,
                "income_chart_values": income_chart_values,
                "wallets": list(
                    Wallet.objects
                    .filter(user_id=self.request.user)
                    .values("id", "wallet_name", "wallet_balance")
                    .order_by("wallet_name")
                ),
            })
            return ctx
