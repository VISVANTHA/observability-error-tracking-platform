"""Console notification channel."""

from __future__ import annotations

from typing import Any, Dict


def notify(alert: Dict[str, Any]) -> None:
    print("[ALERT][{}] {} ({}) project={}".format(
        alert.get("severity"),
        alert.get("rule"),
        alert.get("status"),
        alert.get("project"),
    ))
