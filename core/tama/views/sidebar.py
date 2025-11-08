from __future__ import annotations

from django.urls import reverse


def build_sidebar_context(active_key: str = "calendar") -> dict:
    items = [
        {
            "key": "tama_top",
            "label": "本日のタイムライン",
            "url": reverse("tama_top"),
            "icon": "??",
        },
        {
            "key": "calendar",
            "label": "カレンダー",
            "url": reverse("tama_calendar"),
            "icon": "??",
        },
        {
            "key": "toma",
            "label": "Total Management",
            "url": "/toma/top/",
            "icon": "??",
        },
    ]

    for item in items:
        item["active"] = item["key"] == active_key

    return {
        "sidebar_items": items,
        "sidebar_title": "TAMA",
        "sidebar_subtitle": "tasks",
    }
