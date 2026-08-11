"""Alert manager."""

from __future__ import annotations

from typing import Any, Dict, List

from .platform_app import get_platform


class AlertManager:
    def list(self) -> List[Dict[str, Any]]:
        return get_platform().db.get_collection("alerts")

    def acknowledge(self, alert_id: str) -> Dict[str, Any]:
        return get_platform().acknowledge_alert(alert_id)
