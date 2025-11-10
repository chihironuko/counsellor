from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import FormView

from tama.constants.choices import WORKING_FLAG
from tama.forms import ScheduleCategoryForm
from tama.models.schedule_category import ScheduleCategory
from tama.views.sidebar import build_sidebar_context


class ScheduleCategoryManageView(LoginRequiredMixin, FormView):
    template_name = "tama/category_form.html"
    form_class = ScheduleCategoryForm
    success_url = reverse_lazy("tama_category_create")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "カテゴリを追加しました。")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        label_map = dict(WORKING_FLAG)
        categories = (
            ScheduleCategory.objects.filter(
                user_id=self.request.user,
                deleted_at__isnull=True,
            )
            .order_by("-created_at")
        )
        category_rows = [
            {
                "name": category.schedule_category_name,
                "label": label_map.get(category.working_flag, str(category.working_flag)),
                "wage": category.wage,
                "created": category.created_at,
            }
            for category in categories
        ]
        ctx.update(
            {
                "categories": category_rows,
            }
        )
        ctx.update(build_sidebar_context("categories"))
        return ctx
