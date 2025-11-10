from __future__ import annotations

import calendar
from collections import defaultdict
from datetime import date, datetime, time, timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.views.generic import TemplateView
from django.db.models import Q

from django.urls import reverse

from tama.models.schedule import Schedule
from tama.views.sidebar import build_sidebar_context


class CalendarHelperMixin:
    def _ensure_aware(self, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        tz = timezone.get_current_timezone()
        if timezone.is_naive(value):
            return timezone.make_aware(value, tz)
        return timezone.localtime(value, tz)

    def _month_bounds(self, first_day: date) -> tuple[date, date]:
        _, last_day = calendar.monthrange(first_day.year, first_day.month)
        return first_day, date(first_day.year, first_day.month, last_day)

    def _shift_month(self, first_day: date, delta: int) -> date:
        year = first_day.year + (first_day.month - 1 + delta) // 12
        month = (first_day.month - 1 + delta) % 12 + 1
        return date(year, month, 1)

    def _get_schedules_in_range(self, start_date: date, end_date: date):
        user = self.request.user
        tz = timezone.get_current_timezone()
        start_dt = timezone.make_aware(datetime.combine(start_date, time.min), tz)
        end_dt = timezone.make_aware(datetime.combine(end_date, time.max), tz)

        return (
            Schedule.objects
            .filter(user_id=user, deleted_at__isnull=True)
            .filter(
                Q(all_day__range=(start_date, end_date)) |
                Q(start_at__isnull=False, start_at__lte=end_dt, end_at__gte=start_dt) |
                Q(start_at__isnull=False, end_at__isnull=True, start_at__date__range=(start_date, end_date)) |
                Q(end_at__isnull=False, start_at__isnull=True, end_at__date__range=(start_date, end_date))
            )
            .select_related("schedule_category_id")
        )

    def _group_schedules_by_day(self, schedules, range_start: date, range_end: date):
        events_map: dict[date, list[dict]] = defaultdict(list)
        for schedule in schedules:
            if schedule.all_day:
                target = schedule.all_day
                if range_start <= target <= range_end:
                    events_map[target].append(self._serialize_schedule(schedule, target))
                continue

            start_dt = self._ensure_aware(schedule.start_at)
            end_dt = self._ensure_aware(schedule.end_at)

            if start_dt is None and end_dt is None:
                continue

            if start_dt is None:
                tz = timezone.get_current_timezone()
                start_dt = timezone.make_aware(datetime.combine(range_start, time.min), tz)
            if end_dt is None:
                end_dt = start_dt + timedelta(hours=1)

            current_day = start_dt.date()
            final_day = end_dt.date()

            while current_day <= final_day:
                if range_start <= current_day <= range_end:
                    events_map[current_day].append(self._serialize_schedule(schedule, current_day))
                current_day += timedelta(days=1)

        for day_events in events_map.values():
            day_events.sort(key=lambda item: (item.get("_sort_key", ()), item.get("name")))
            for item in day_events:
                item.pop("_sort_key", None)

        return events_map

    def _serialize_schedule(self, schedule: Schedule, target_day: date) -> dict:
        tz = timezone.get_current_timezone()
        day_start = timezone.make_aware(datetime.combine(target_day, time.min), tz)
        day_end = day_start + timedelta(days=1)

        category = schedule.schedule_category_id
        color = getattr(category, "display_color", None)
        category_name = getattr(category, "schedule_category_name", "")

        if schedule.all_day:
            return {
                "id": schedule.id,
                "name": schedule.schedule_name,
                "category": category_name,
                "color": color,
                "target_day": target_day,
                "time": "終日",
                "detail": schedule.schedule_detail or "",
                "is_all_day": True,
                "start_minutes": 0,
                "end_minutes": 1440,
                "duration_minutes": 1440,
                "spans_before": False,
                "spans_after": False,
                "can_drag": False,
                "_sort_key": (0, 0),
            }

        start_dt = self._ensure_aware(schedule.start_at) or day_start
        end_dt = self._ensure_aware(schedule.end_at)
        if end_dt is None:
            end_dt = start_dt + timedelta(hours=1)

        display_start = max(start_dt, day_start)
        display_end = min(end_dt, day_end)

        if display_end <= display_start:
            display_end = min(display_start + timedelta(minutes=30), day_end)

        start_minutes = int((display_start - day_start).total_seconds() // 60)
        start_minutes = max(0, min(start_minutes, 1439))
        start_minutes = (start_minutes // 30) * 30

        end_minutes = int((display_end - day_start).total_seconds() // 60)
        duration_minutes = max(end_minutes - start_minutes, 0)

        if duration_minutes < 30:
            end_minutes = min(start_minutes + 30, 1440)
            duration_minutes = end_minutes - start_minutes

        spans_before = start_dt < day_start
        spans_after = end_dt > day_end

        return {
            "id": schedule.id,
            "name": schedule.schedule_name,
            "category": category_name,
            "color": color,
            "target_day": target_day,
            "time": self._format_schedule_time(schedule, target_day),
            "detail": schedule.schedule_detail or "",
            "is_all_day": False,
            "start_minutes": start_minutes,
            "end_minutes": end_minutes,
            "duration_minutes": duration_minutes,
            "spans_before": spans_before,
            "spans_after": spans_after,
            "can_drag": not spans_before and not spans_after,
            "_sort_key": (1, start_minutes),
        }

    def _format_schedule_time(self, schedule: Schedule, target_day: date) -> str:
        if schedule.all_day:
            return "終日"

        start_dt = self._ensure_aware(schedule.start_at)
        end_dt = self._ensure_aware(schedule.end_at)
        if not start_dt:
            return ""

        tz = timezone.get_current_timezone()
        day_start = timezone.make_aware(datetime.combine(target_day, time.min), tz)
        day_end = day_start + timedelta(days=1)

        display_start = max(start_dt, day_start)
        display_end = end_dt or start_dt
        if end_dt is None:
            display_end = start_dt + timedelta(hours=1)
        display_end = min(display_end, day_end)

        fmt = "%H:%M"
        start_str = timezone.localtime(display_start).strftime(fmt)
        if not end_dt:
            return start_str

        end_str = timezone.localtime(display_end).strftime(fmt)
        if start_dt.date() == end_dt.date():
            return f"{start_str} - {end_str}"
        if target_day == start_dt.date():
            return f"{start_str} - →"
        if target_day == end_dt.date():
            return f"← - {end_str}"
        return "→"


class ScheduleCalendarView(CalendarHelperMixin, LoginRequiredMixin, TemplateView):
    template_name = "tama/calendar.html"

    def _parse_month(self, month_str: str | None) -> date:
        if not month_str:
            return timezone.localdate().replace(day=1)
        try:
            dt = datetime.strptime(month_str, "%Y-%m")
            return date(dt.year, dt.month, 1)
        except (TypeError, ValueError):
            return timezone.localdate().replace(day=1)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        month_param = self.request.GET.get("month")
        month_start = self._parse_month(month_param)
        month_first, month_last = self._month_bounds(month_start)

        cal = calendar.Calendar(firstweekday=6)
        weeks = cal.monthdatescalendar(month_start.year, month_start.month)

        schedules = self._get_schedules_in_range(month_first, month_last)
        events_map = self._group_schedules_by_day(schedules, month_first, month_last)

        display_weeks = []
        today = timezone.localdate()
        for week in weeks:
            row = []
            for day in week:
                row.append({
                    "date": day,
                    "is_current_month": day.month == month_start.month,
                    "is_today": day == today,
                    "events": events_map.get(day, []),
                })
            display_weeks.append(row)

        prev_month = self._shift_month(month_start, -1)
        next_month = self._shift_month(month_start, 1)

        ctx.update({
            "weeks": display_weeks,
            "month_label": f"{month_start.year}年{month_start.month}月",
            "month_param": month_start.strftime("%Y-%m"),
            "prev_month_param": prev_month.strftime("%Y-%m"),
            "next_month_param": next_month.strftime("%Y-%m"),
        })
        ctx.update(build_sidebar_context("calendar"))
        return ctx


class ScheduleDayDetailView(CalendarHelperMixin, LoginRequiredMixin, TemplateView):
    template_name = "tama/calendar_day.html"

    WEEKDAY_LABELS = ["月", "火", "水", "木", "金", "土", "日"]

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        year = kwargs.get("year")
        month = kwargs.get("month")
        day = kwargs.get("day")

        try:
            target_date = date(int(year), int(month), int(day))
        except Exception:
            target_date = timezone.localdate()

        schedules = self._get_schedules_in_range(target_date, target_date)
        events_map = self._group_schedules_by_day(schedules, target_date, target_date)
        events = events_map.get(target_date, [])

        all_day_events = [event for event in events if event.get("is_all_day")]
        timed_events = [event for event in events if not event.get("is_all_day")]
        timeline_events = timed_events + all_day_events
        timeline_events.sort(key=lambda item: (item.get("start_minutes", 0), item.get("name")))

        prev_day = target_date - timedelta(days=1)
        next_day = target_date + timedelta(days=1)

        offset = timezone.localtime(timezone.now()).utcoffset()
        if offset is not None:
            total_minutes = int(offset.total_seconds() // 60)
            sign = "+" if total_minutes >= 0 else "-"
            abs_minutes = abs(total_minutes)
            offset_hours = abs_minutes // 60
            offset_minutes = abs_minutes % 60
            timezone_label = f"GMT{sign}{offset_hours:02d}:{offset_minutes:02d}"
        else:
            timezone_label = ""

        today = timezone.localdate()

        ctx.update({
            "target_date": target_date,
            "weekday_label": self.WEEKDAY_LABELS[target_date.weekday()],
            "all_day_events": all_day_events,
            "timeline_events": timeline_events,
            "hours": [{"value": h, "label": f"{h:02d}:00"} for h in range(24)],
            "timezone_label": timezone_label,
            "is_today": target_date == today,
            "prev_day_url": reverse("tama_calendar_day", kwargs={
                "year": prev_day.year,
                "month": prev_day.month,
                "day": prev_day.day,
            }),
            "next_day_url": reverse("tama_calendar_day", kwargs={
                "year": next_day.year,
                "month": next_day.month,
                "day": next_day.day,
            }),
            "month_url": f"{reverse('tama_calendar')}?month={target_date.strftime('%Y-%m')}",
            "today_url": reverse("tama_calendar_day", kwargs={
                "year": today.year,
                "month": today.month,
                "day": today.day,
            }),
        })
        ctx.update(build_sidebar_context("calendar"))
        return ctx


class TamaTopView(CalendarHelperMixin, LoginRequiredMixin, TemplateView):
    template_name = "tama/top.html"
    WEEKDAY_LABELS = ScheduleDayDetailView.WEEKDAY_LABELS

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        target_date = timezone.localdate()

        schedules = self._get_schedules_in_range(target_date, target_date)
        events_map = self._group_schedules_by_day(schedules, target_date, target_date)
        events = events_map.get(target_date, [])

        all_day_events = [event for event in events if event.get("is_all_day")]
        timed_events = [event for event in events if not event.get("is_all_day")]
        timeline_events = timed_events + all_day_events
        timeline_events.sort(key=lambda item: (item.get("start_minutes", 0), item.get("name")))

        paid_minutes, paid_task_count = self._calculate_paid_minutes(schedules, target_date)
        paid_hours = paid_minutes / 60 if paid_minutes else 0

        ctx.update({
            "target_date": target_date,
            "weekday_label": self.WEEKDAY_LABELS[target_date.weekday()],
            "all_day_events": all_day_events,
            "timeline_events": timeline_events,
            "hours": [{"value": h, "label": f"{h:02d}:00"} for h in range(24)],
            "paid_minutes": paid_minutes,
            "paid_hours": paid_hours,
            "paid_duration_label": self._format_duration_label(paid_minutes),
            "paid_task_count": paid_task_count,
            "calendar_url": reverse("tama_calendar"),
            "day_detail_url": reverse("tama_calendar_day", kwargs={
                "year": target_date.year,
                "month": target_date.month,
                "day": target_date.day,
            }),
            "week_url": reverse("tama_week"),
        })
        ctx.update(build_sidebar_context("tama_top"))
        return ctx

    def _calculate_paid_minutes(self, schedules, target_date: date) -> tuple[int, int]:
        tz = timezone.get_current_timezone()
        day_start = timezone.make_aware(datetime.combine(target_date, time.min), tz)
        day_end = day_start + timedelta(days=1)
        minutes = 0
        task_count = 0

        for schedule in schedules:
            category = getattr(schedule, "schedule_category_id", None)
            if not category:
                continue

            working_flag = getattr(category, "working_flag", 0)
            wage = getattr(category, "wage", None)
            if working_flag != 1 or not wage:
                continue

            if schedule.all_day:
                minutes += 1440
                task_count += 1
                continue

            start_dt = self._ensure_aware(schedule.start_at)
            end_dt = self._ensure_aware(schedule.end_at)
            if start_dt is None and end_dt is None:
                continue
            if start_dt is None and end_dt is not None:
                start_dt = end_dt - timedelta(hours=1)
            if end_dt is None and start_dt is not None:
                end_dt = start_dt + timedelta(hours=1)
            if start_dt is None or end_dt is None:
                continue

            window_start = max(start_dt, day_start)
            window_end = min(end_dt, day_end)
            if window_end <= window_start:
                continue

            minutes += int((window_end - window_start).total_seconds() // 60)
            task_count += 1

        return minutes, task_count

    def _format_duration_label(self, minutes: int) -> str:
        if minutes <= 0:
            return "0分"
        hours = minutes // 60
        mins = minutes % 60
        parts = []
        if hours:
            parts.append(f"{hours}時間")
        if mins:
            parts.append(f"{mins}分")
        return "".join(parts)


class TamaWeekView(CalendarHelperMixin, LoginRequiredMixin, TemplateView):
    template_name = "tama/week.html"
    WEEKDAY_LABELS = ["月", "火", "水", "木", "金", "土", "日"]

    def _resolve_start_date(self) -> date:
        today = timezone.localdate()
        start_param = self.request.GET.get("start")
        if start_param:
            try:
                candidate = datetime.strptime(start_param, "%Y-%m-%d").date()
            except ValueError:
                candidate = today
        else:
            candidate = today
        return candidate - timedelta(days=candidate.weekday())

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        week_start = self._resolve_start_date()
        week_end = week_start + timedelta(days=6)

        schedules = self._get_schedules_in_range(week_start, week_end)
        events_map = self._group_schedules_by_day(schedules, week_start, week_end)

        week_days = []
        for offset in range(7):
            current_day = week_start + timedelta(days=offset)
            events = events_map.get(current_day, [])
            all_day_events = [event for event in events if event.get("is_all_day")]
            timed_events = [event for event in events if not event.get("is_all_day")]
            timed_events.sort(key=lambda item: (item.get("start_minutes", 0), item.get("name")))
            week_days.append({
                "date": current_day,
                "weekday_label": self.WEEKDAY_LABELS[offset],
                "all_day_events": all_day_events,
                "timed_events": timed_events,
            })

        prev_week = (week_start - timedelta(days=7)).strftime("%Y-%m-%d")
        next_week = (week_start + timedelta(days=7)).strftime("%Y-%m-%d")

        ctx.update({
            "week_days": week_days,
            "week_start": week_start,
            "week_end": week_end,
            "prev_week_param": prev_week,
            "next_week_param": next_week,
            "today": timezone.localdate(),
        })
        ctx.update(build_sidebar_context("tama_top"))
        return ctx
