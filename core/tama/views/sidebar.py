from __future__ import annotations

from django.urls import reverse


def build_sidebar_context(active_key: str = "calendar") -> dict:
    calendar_section = {
        "key": "calendar_section",
        "label": "カレンダー",
        "icon": "CAL",
        "items": [
            {
                "key": "calendar",
                "label": "月カレンダー",
                "url": reverse("tama_calendar"),
            },
            {
                "key": "week",
                "label": "週間タイムライン",
                "url": reverse("tama_week"),
            },
            {
                "key": "tama_top",
                "label": "当日タイムライン",
                "url": reverse("tama_top"),
            },
            {
                "key": "categories",
                "label": "カテゴリ管理",
                "url": reverse("tama_category_create"),
            },
        ],
    }

    for item in calendar_section["items"]:
        item["active"] = item["key"] == active_key

    return {
        "sidebar_sections": [calendar_section],
        "sidebar_title": "TAMA",
        "sidebar_subtitle": "tasks",
    }
