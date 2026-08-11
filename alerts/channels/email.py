"""Email notification channel (stub that records intent)."""

from __future__ import annotations

from typing import Any, Dict


def notify(alert: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "channel": "email",
        "to": "ops@example.com",
        "subject": "[Alert] {}".format(alert.get("rule")),
        "body": str(alert),
        "status": "queued",
    }
