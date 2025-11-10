from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView

from moma.models.transaction_category import TransactionCategory
from moma.constants.choices import TRANSACTION_TYPE


class TransactionCategoryListView(LoginRequiredMixin, ListView):
    model = TransactionCategory
    template_name = "moma/transaction_category_list.html"
    context_object_name = "categories"
    paginate_by = 50

    def get_queryset(self):
        qs = TransactionCategory.objects.select_related("parent_category").order_by("category_name")
        type_map = dict(TRANSACTION_TYPE)
        for cat in qs:
            vals = cat.category_type or []
            cat.type_display = "/".join(type_map.get(v, str(v)) for v in vals)
        return qs

