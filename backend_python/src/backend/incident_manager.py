"""Backend incident manager facade."""

from __future__ import annotations

from typing import Any, Dict, List

from .platform_app import get_platform


class IncidentManagerFacade:
    def list(self) -> List[Dict[str, Any]]:
        return get_platform().incidents.list()

    def resolve(self, incident_id: str) -> Dict[str, Any]:
        return get_platform().resolve_incident(incident_id)
