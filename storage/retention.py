"""Retention policy helpers."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List


def _parse_ts(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    text = str(value or "")
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return datetime.now(timezone.utc)


class RetentionPolicy:
    def __init__(self, days: Dict[str, int]):
        self.days = days

    def filter_old(self, collection: str, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        keep_days = int(self.days.get(collection, 30))
        cutoff = datetime.now(timezone.utc) - timedelta(days=keep_days)
        kept = []
        for item in items:
            ts = _parse_ts(item.get("timestamp") or item.get("created") or item.get("triggered_at"))
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            if ts >= cutoff:
                kept.append(item)
        return kept
