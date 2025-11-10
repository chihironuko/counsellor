from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView
from django.urls import reverse

from moma.models.transaction_category import TransactionCategory
from moma.forms.transaction_category import TransactionCategoryForm


class TransactionCategoryCreateView(LoginRequiredMixin, CreateView):
    model = TransactionCategory
    form_class = TransactionCategoryForm
    template_name = "moma/transaction_category_form.html"

    def get_success_url(self):
        return reverse("transaction_list")

