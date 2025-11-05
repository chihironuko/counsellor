from collections import OrderedDict
from django import forms

from moma.models.subscription import Subscription
from moma.models.wallet import Wallet
from moma.models.transaction_category import TransactionCategory


class SubscriptionForm(forms.ModelForm):
    class Meta:
        model = Subscription
        fields = [
            "wallet_id",
            "category_id",
            "subscription_name",
            "subscription_amount",
            "billing_cycle_type",
            "billing_monthly_cycle",
            "billing_daily_cycle",
            "billing_date",
            "initial_billing_date",
        ]

        widgets = {
            "initial_billing_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        # Limit wallets to current user
        if user is not None:
            self.fields["wallet_id"].queryset = Wallet.objects.filter(user_id=user)

        # Group categories into optgroups (収入/支出/振替 組み合わせ)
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

        qs = TransactionCategory.objects.all().values("id", "category_name", "category_type")
        for row in qs:
            label = group_label(row.get("category_type"))
            groups[label].append((row["id"], row["category_name"]))

        grouped_choices = [(label, items) for label, items in groups.items() if items]
        self.fields["category_id"].widget = forms.Select(choices=grouped_choices)

    def clean(self):
        cleaned = super().clean()
        btype = cleaned.get("billing_cycle_type")
        daily = cleaned.get("billing_daily_cycle")
        monthly = cleaned.get("billing_monthly_cycle")
        date = cleaned.get("billing_date")

        if btype == 0 and daily is None:
            self.add_error("billing_daily_cycle", "N日ごとの場合は日数を入力してください。")
        if btype in (1, 2) and monthly is None:
            self.add_error("billing_monthly_cycle", "月末/月初の場合は月間請求間隔を入力してください。")
        if btype == 3 and (date is None or not (1 <= int(date) <= 28)):
            self.add_error("billing_date", "毎月同日の場合は1-28の請求日を入力してください。")
        return cleaned

