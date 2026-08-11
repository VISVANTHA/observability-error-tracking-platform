"""Webhook notification channel (stub that records intent)."""

from __future__ import annotations

from typing import Any, Dict


def notify(alert: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "channel": "webhook",
        "url": "https://hooks.example.com/observability",
        "payload": alert,
        "status": "queued",
    }
