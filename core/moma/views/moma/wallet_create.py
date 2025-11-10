from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView
from django.urls import reverse

from moma.models.wallet import Wallet
from moma.forms.wallet import WalletForm


class WalletCreateView(LoginRequiredMixin, CreateView):
    model = Wallet
    template_name = "moma/wallet_form.html"
    form_class = WalletForm

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.user_id = self.request.user
        obj.save()
        self.object = obj
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("transaction_list")

