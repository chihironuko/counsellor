from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView
from django.urls import reverse

from moma.models.subscription import Subscription
from moma.forms.subscription import SubscriptionForm


class SubscriptionCreateView(LoginRequiredMixin, CreateView):
    model = Subscription
    template_name = "moma/subscription_form.html"
    form_class = SubscriptionForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.user_id = self.request.user
        obj.save()
        self.object = obj
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("transaction_list")

