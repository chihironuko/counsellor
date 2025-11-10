from __future__ import annotations

import calendar
from datetime import date, datetime, time, timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Min, Sum
from django.utils import timezone
from django.views.generic import TemplateView

from moma.models.subscription import Subscription
from moma.models.transaction import Transaction
from tama.models.schedule_category import ScheduleCategory
from tama.views.calendar import CalendarHelperMixin


class DashboardView(CalendarHelperMixin, LoginRequiredMixin, TemplateView):
    """Total management dashboard: schedules + finance snapshot."""

    template_name = "toma/dashboard.html"
    WEEKDAY_LABELS = ["日", "月", "火", "水", "木", "金", "土"]

    def _parse_month(self, month_value: str | None) -> date:
        if not month_value:
            return timezone.localdate().replace(day=1)
        try:
            parsed = datetime.strptime(month_value, "%Y-%m")
            return date(parsed.year, parsed.month, 1)
        except (TypeError, ValueError):
            return timezone.localdate().replace(day=1)

    def _calculate_monthly_spending(self, month_first: date, month_last: date) -> tuple[int, int]:
        """Return (transaction_withdrawals, active_subscription_total) for the user."""
        tz = timezone.get_current_timezone()
        month_start_dt = timezone.make_aware(datetime.combine(month_first, time.min), tz)
        month_end_dt = timezone.make_aware(datetime.combine(month_last, time.max), tz)
        user = self.request.user

        expenses = (
            Transaction.objects
            .filter(
                user_id=user,
                deleted_at__isnull=True,
                transaction_date__range=(month_start_dt, month_end_dt),
            )
            .aggregate(total=Sum("withdrawal_amount"))
            .get("total") or 0
        )

        subscription_total = (
            Subscription.objects
            .filter(
                user_id=user,
                deleted_at__isnull=True,
                subscribe_status=True,
            )
            .aggregate(total=Sum("subscription_amount"))
            .get("total") or 0
        )
        return expenses, subscription_total

    def _resolve_schedule_window(
        self,
        schedule,
        tz,
        month_start_dt: datetime,
        month_end_dt: datetime,
    ) -> tuple[datetime | None, datetime | None]:
        """Return the schedule window clipped to month range."""
        start_dt: datetime | None = None
        end_dt: datetime | None = None

        if schedule.all_day:
            start_dt = timezone.make_aware(datetime.combine(schedule.all_day, time.min), tz)
            end_dt = start_dt + timedelta(days=1)
        else:
            start_dt = self._ensure_aware(schedule.start_at)
            end_dt = self._ensure_aware(schedule.end_at)
            if start_dt is None and end_dt is None:
                return None, None
            if start_dt is None and end_dt is not None:
                start_dt = end_dt - timedelta(hours=1)
            if end_dt is None and start_dt is not None:
                end_dt = start_dt + timedelta(hours=1)

        if start_dt is None or end_dt is None:
            return None, None

        clipped_start = max(start_dt, month_start_dt)
        clipped_end = min(end_dt, month_end_dt)
        if clipped_end <= clipped_start:
            return None, None
        return clipped_start, clipped_end

    def _calculate_work_time_and_income(self, schedules, month_first: date, month_last: date) -> dict:
        """Return accumulated hours/amount for completed vs planned work schedules."""
        tz = timezone.get_current_timezone()
        month_start_dt = timezone.make_aware(datetime.combine(month_first, time.min), tz)
        month_end_dt = timezone.make_aware(datetime.combine(month_last, time.max), tz)
        now = timezone.now()

        earned_hours = 0.0
        planned_hours = 0.0
        earned_amount = 0.0
        planned_amount = 0.0

        for schedule in schedules:
            category = getattr(schedule, "schedule_category_id", None)
            if not category:
                continue
            wage = getattr(category, "wage", None)
            working_flag = getattr(category, "working_flag", 0)
            if wage in (None, 0) or working_flag != 1:
                continue

            start_dt, end_dt = self._resolve_schedule_window(schedule, tz, month_start_dt, month_end_dt)
            if not start_dt or not end_dt:
                continue

            hours = (end_dt - start_dt).total_seconds() / 3600
            if hours <= 0:
                continue

            amount = wage * hours

            if end_dt <= now:
                earned_hours += hours
                earned_amount += amount
            else:
                planned_hours += hours
                planned_amount += amount

        return {
            "earned_hours": earned_hours,
            "planned_hours": planned_hours,
            "earned_amount": earned_amount,
            "planned_amount": planned_amount,
        }

    def _get_lowest_hourly_wage(self, user):
        """Return the lowest positive hourly wage among working schedule categories."""
        return (
            ScheduleCategory.objects
            .filter(
                user_id=user,
                working_flag=1,
                deleted_at__isnull=True,
                wage__isnull=False,
                wage__gt=0,
            )
            .aggregate(min_wage=Min("wage"))
            .get("min_wage")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        month_param = self.request.GET.get("month")
        month_start = self._parse_month(month_param)
        month_first, month_last = self._month_bounds(month_start)

        cal = calendar.Calendar(firstweekday=6)
        month_weeks = cal.monthdatescalendar(month_start.year, month_start.month)

        schedules = self._get_schedules_in_range(month_first, month_last)
        events_map = self._group_schedules_by_day(schedules, month_first, month_last)
        today = timezone.localdate()
        monthly_expense_total, subscription_monthly_total = self._calculate_monthly_spending(month_first, month_last)
        total_with_subscriptions = monthly_expense_total + subscription_monthly_total
        work_income = self._calculate_work_time_and_income(schedules, month_first, month_last)
        min_hourly_wage = self._get_lowest_hourly_wage(self.request.user)
        projected_income = work_income["earned_amount"] + work_income["planned_amount"]
        remaining_amount = max(0, total_with_subscriptions - projected_income)
        required_hours = None
        if min_hourly_wage:
            required_hours = remaining_amount / min_hourly_wage if remaining_amount > 0 else 0

        grid = []
        for week in month_weeks:
            grid.append([
                {
                    "date": day,
                    "is_current_month": day.month == month_start.month,
                    "is_today": day == today,
                    "events": events_map.get(day, []),
                }
                for day in week
            ])

        prev_month = self._shift_month(month_start, -1)
        next_month = self._shift_month(month_start, 1)
        month_events_count = sum(len(day_events) for day_events in events_map.values())
        today_events = events_map.get(today, []) if month_first <= today <= month_last else []

        ctx.update({
            "weeks": grid,
            "weekday_labels": self.WEEKDAY_LABELS,
            "month_label": f"{month_start.year}年{month_start.month}月",
            "month_param": month_start.strftime("%Y-%m"),
            "prev_month_param": prev_month.strftime("%Y-%m"),
            "next_month_param": next_month.strftime("%Y-%m"),
            "month_events_count": month_events_count,
            "today_events": today_events,
            "today_date": today,
            "monthly_expense_total": monthly_expense_total,
            "subscription_monthly_total": subscription_monthly_total,
            "monthly_total_with_subscriptions": total_with_subscriptions,
            "earned_work_amount": round(work_income["earned_amount"]),
            "planned_work_amount": round(work_income["planned_amount"]),
            "earned_work_hours": work_income["earned_hours"],
            "planned_work_hours": work_income["planned_hours"],
            "required_work_hours": required_hours,
            "lowest_hourly_wage": min_hourly_wage,
            "remaining_amount_to_cover": round(remaining_amount),
        })
        return ctx
