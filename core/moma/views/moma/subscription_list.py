from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView

from moma.models.subscription import Subscription
from moma.constants.choices import BILLING_CYCLE_TYPE


class SubscriptionListView(LoginRequiredMixin, ListView):
    model = Subscription
    template_name = "moma/subscription_list.html"
    context_object_name = "subscriptions"
    paginate_by = 50

    def get_queryset(self):
        qs = (
            Subscription.objects.select_related("wallet_id", "category_id")
            .filter(user_id=self.request.user)
            .order_by("subscription_name", "id")
        )
        type_map = dict(BILLING_CYCLE_TYPE)
        for s in qs:
            s.billing_cycle_display = type_map.get(s.billing_cycle_type, str(s.billing_cycle_type))
        return qs

