from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView

from moma.models.wallet import Wallet
from moma.constants.choices import WALLET_TYPE


class WalletListView(LoginRequiredMixin, ListView):
    model = Wallet
    template_name = "moma/wallet_list.html"
    context_object_name = "wallets"
    paginate_by = 50

    def get_queryset(self):
        qs = Wallet.objects.filter(user_id=self.request.user)

        params = self.request.GET
        wtype = params.get("wallet_type")
        q = params.get("q")
        min_bal = params.get("min_balance")
        max_bal = params.get("max_balance")

        if wtype not in (None, ""):
            qs = qs.filter(wallet_type=wtype)
        if q:
            qs = qs.filter(wallet_name__icontains=q)
        try:
            if min_bal not in (None, ""):
                qs = qs.filter(wallet_balance__gte=int(min_bal))
        except ValueError:
            pass
        try:
            if max_bal not in (None, ""):
                qs = qs.filter(wallet_balance__lte=int(max_bal))
        except ValueError:
            pass

        qs = qs.order_by("wallet_name", "id")
        type_map = dict(WALLET_TYPE)
        for w in qs:
            w.type_display = type_map.get(w.wallet_type, str(w.wallet_type))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["wallet_type_choices"] = WALLET_TYPE
        ctx["current"] = {
            "wallet_type": self.request.GET.get("wallet_type", ""),
            "q": self.request.GET.get("q", ""),
            "min_balance": self.request.GET.get("min_balance", ""),
            "max_balance": self.request.GET.get("max_balance", ""),
        }
        return ctx
