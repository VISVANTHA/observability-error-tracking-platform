"""Event manager."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .platform_app import get_platform


class EventManager:
    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        return get_platform().events.list(filters)

    def create(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return get_platform().ingest_event(payload)
