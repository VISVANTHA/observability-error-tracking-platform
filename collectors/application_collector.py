"""Application-level collector helpers."""

from __future__ import annotations

from typing import Any, Dict

from processing.normalization import utc_now_iso


def collect_app_metric(name: str, value: float, project: str = "default") -> Dict[str, Any]:
    return {
        "name": name,
        "value": value,
        "timestamp": utc_now_iso(),
        "service": "application",
        "project": project,
        "tags": {"collector": "application"},
    }
