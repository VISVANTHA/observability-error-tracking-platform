"""System collector helpers."""

from __future__ import annotations

import os
from typing import Any, Dict

from processing.normalization import utc_now_iso


def collect_system_snapshot() -> Dict[str, Any]:
    return {
        "name": "system.cpu_count",
        "value": float(os.cpu_count() or 1),
        "timestamp": utc_now_iso(),
        "service": "system",
        "project": "platform",
        "tags": {"collector": "system"},
    }
