"""Incident timeline helpers."""

from __future__ import annotations

from typing import Any, Dict, List

from processing.normalization import utc_now_iso


def add_event(timeline: List[Dict[str, Any]], event_type: str, detail: str) -> List[Dict[str, Any]]:
    timeline = list(timeline or [])
    timeline.append(
        {
            "timestamp": utc_now_iso(),
            "event": event_type,
            "detail": detail,
        }
    )
    return timeline
