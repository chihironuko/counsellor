from collections import OrderedDict
from django import forms

from moma.models.transaction_category import TransactionCategory
from moma.constants.choices import TRANSACTION_TYPE


class TransactionCategoryForm(forms.ModelForm):
    category_type = forms.TypedMultipleChoiceField(
        label='収支分類',
        choices=TRANSACTION_TYPE,
        coerce=int,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = TransactionCategory
        fields = [
            'category_name',
            'category_type',
            'parent_category',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 振替(2)は選択不可にするため、収支分類の選択肢から除外
        self.fields["category_type"].choices = [
            (val, label) for val, label in TRANSACTION_TYPE if val != 2
        ]

        # 親カテゴリの選択肢を収入/支出/振替でoptgroup分け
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
        choices = [("", "---------")] + grouped_choices
        self.fields["parent_category"].widget = forms.Select(choices=choices)
