from collections import OrderedDict

from django import forms

from moma.models.transaction import Transaction
from moma.models.transaction_category import TransactionCategory


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = [
            "wallet_id",
            "to_wallet",
            "transaction_date",
            "transaction_name",
            "category_id",
            "income_category",
            "deposit_amount",
            "withdrawal_amount",
            "remarks",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Group categories by their type combinations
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
            t = tuple(sorted(types or []))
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
            label = group_label(row.get("category_type") or [])
            groups[label].append((row["id"], row["category_name"]))

        grouped_choices = [(label, items) for label, items in groups.items() if items]

        # Keep ModelChoiceField for validation, but render grouped choices via widget
        self.fields["category_id"].widget = forms.Select(choices=grouped_choices)

