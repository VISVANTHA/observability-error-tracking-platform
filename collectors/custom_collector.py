"""Custom collector helpers."""

from __future__ import annotations

from typing import Any, Dict

from processing.normalization import utc_now_iso


def collect_custom(name: str, value: float, **tags: Any) -> Dict[str, Any]:
    return {
        "name": name,
        "value": value,
        "timestamp": utc_now_iso(),
        "service": "custom",
        "project": tags.get("project", "default"),
        "tags": dict(tags),
    }
