from __future__ import annotations

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.views.generic import CreateView, UpdateView, View

from tama.forms import ScheduleForm
from tama.models.schedule import Schedule
from tama.views.sidebar import build_sidebar_context


def _resolve_target_date(schedule: Schedule):
    if schedule.all_day:
        return schedule.all_day
    if schedule.start_at:
        return timezone.localtime(schedule.start_at).date()
    if schedule.end_at:
        return timezone.localtime(schedule.end_at).date()
    return timezone.localdate()


class ScheduleCreateView(LoginRequiredMixin, CreateView):
    template_name = "tama/schedule_edit.html"
    form_class = ScheduleForm
    model = Schedule

    def form_valid(self, form):
        form.instance.user_id = self.request.user
        return super().form_valid(form)

    def get_initial(self):
        initial = super().get_initial()
        date_str = self.request.GET.get("date")
        start_minutes = self.request.GET.get("start_minutes")
        duration = self.request.GET.get("duration_minutes")
        try:
            date = (
                timezone.datetime.strptime(date_str, "%Y-%m-%d").date()
                if date_str
                else None
            )
        except (TypeError, ValueError):
            date = None

        try:
            start_minutes = int(start_minutes)
        except (TypeError, ValueError):
            start_minutes = None
        try:
            duration = int(duration)
        except (TypeError, ValueError):
            duration = 60

        if date and start_minutes is not None:
            tz = timezone.get_current_timezone()
            day_start = timezone.make_aware(
                timezone.datetime.combine(date, timezone.datetime.min.time()), tz
            )
            start_dt = day_start + timezone.timedelta(minutes=start_minutes)
            end_dt = start_dt + timezone.timedelta(minutes=duration or 60)
            initial["start_at"] = start_dt
            initial["end_at"] = end_dt

        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_success_url(self):
        target_date = _resolve_target_date(self.object)
        return reverse(
            "tama_calendar_day",
            kwargs={
                "year": target_date.year,
                "month": target_date.month,
                "day": target_date.day,
            },
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        target_date = self.request.GET.get("date")
        try:
            target_date = (
                timezone.datetime.strptime(target_date, "%Y-%m-%d").date()
                if target_date
                else timezone.localdate()
            )
        except (TypeError, ValueError):
            target_date = timezone.localdate()
        cancel_url = reverse(
            "tama_calendar_day",
            kwargs={
                "year": target_date.year,
                "month": target_date.month,
                "day": target_date.day,
            },
        )
        ctx.update(
            {
                "schedule": None,
                "target_date": target_date,
                "cancel_url": cancel_url,
            }
        )
        ctx.update(build_sidebar_context("calendar"))
        return ctx


class ScheduleUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "tama/schedule_edit.html"
    form_class = ScheduleForm
    model = Schedule

    def get_queryset(self):
        return (
            Schedule.objects.filter(
                user_id=self.request.user,
                deleted_at__isnull=True,
            )
            .select_related("schedule_category_id")
            .order_by("pk")
        )

    def get_success_url(self):
        target_date = _resolve_target_date(self.object)
        return reverse(
            "tama_calendar_day",
            kwargs={
                "year": target_date.year,
                "month": target_date.month,
                "day": target_date.day,
            },
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        schedule = self.object
        target_date = _resolve_target_date(schedule)
        ctx.update(
            {
                "schedule": schedule,
                "target_date": target_date,
                "cancel_url": self.get_success_url(),
            }
        )
        ctx.update(build_sidebar_context("calendar"))
        return ctx

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs


class ScheduleDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk: int, *args, **kwargs):
        schedule = get_object_or_404(
            Schedule,
            pk=pk,
            user_id=request.user,
            deleted_at__isnull=True,
        )
        schedule.deleted_at = timezone.now()
        schedule.save(update_fields=["deleted_at"])
        target_date = _resolve_target_date(schedule)
        redirect_url = reverse(
            "tama_calendar_day",
            kwargs={
                "year": target_date.year,
                "month": target_date.month,
                "day": target_date.day,
            },
        )
        return JsonResponse({"ok": True, "redirect_url": redirect_url})

    def get(self, request, *args, **kwargs):
        raise Http404()
