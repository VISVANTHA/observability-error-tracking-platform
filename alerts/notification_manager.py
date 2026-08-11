"""Dispatch alert notifications to channels."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .channels.console import notify as console_notify
from .channels.email import notify as email_notify
from .channels.webhook import notify as webhook_notify


class NotificationManager:
    def __init__(self):
        self.history: List[Dict[str, Any]] = []

    def notify(self, alert: Dict[str, Any], channels: Optional[List[str]] = None) -> List[str]:
        channels = channels or ["console"]
        sent = []
        for channel in channels:
            if channel == "console":
                console_notify(alert)
            elif channel == "email":
                email_notify(alert)
            elif channel == "webhook":
                webhook_notify(alert)
            sent.append(channel)
        self.history.append({"alert_id": alert.get("id"), "channels": sent})
        return sent
