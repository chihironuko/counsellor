from __future__ import annotations

import json
from datetime import datetime, time, timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.utils import timezone
from django.views import View

from tama.models.schedule import Schedule


class ScheduleMoveView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (TypeError, ValueError, json.JSONDecodeError):
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        schedule_id = payload.get("id")
        date_str = payload.get("date")
        start_minutes = payload.get("start_minutes")
        duration_minutes = payload.get("duration_minutes")

        if schedule_id is None or date_str is None:
            return JsonResponse({"error": "Missing parameters"}, status=400)

        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid date"}, status=400)

        try:
            start_minutes = int(start_minutes)
            duration_minutes = max(1, int(duration_minutes or 0))
        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid minutes"}, status=400)

        start_minutes = max(0, start_minutes)
        if duration_minutes > 1440:
            duration_minutes = 1440

        max_start = max(0, 1440 - duration_minutes)
        if start_minutes > max_start:
            start_minutes = max_start

        schedule = (
            Schedule.objects
            .filter(id=schedule_id, user_id=request.user, deleted_at__isnull=True)
            .first()
        )
        if not schedule:
            return JsonResponse({"error": "Schedule not found"}, status=404)

        tz = timezone.get_current_timezone()
        day_start = timezone.make_aware(datetime.combine(target_date, time.min), tz)
        start_at = day_start + timedelta(minutes=start_minutes)
        end_at = start_at + timedelta(minutes=duration_minutes)
        day_end = day_start + timedelta(days=1)
        if end_at > day_end:
            end_at = day_end

        schedule.all_day = None
        schedule.start_at = start_at
        schedule.end_at = end_at
        schedule.save(update_fields=["all_day", "start_at", "end_at", "updated_at"])

        return JsonResponse({
            "status": "ok",
            "start_at": schedule.start_at.isoformat(),
            "end_at": schedule.end_at.isoformat(),
            "start_minutes": start_minutes,
            "duration_minutes": duration_minutes,
        })
