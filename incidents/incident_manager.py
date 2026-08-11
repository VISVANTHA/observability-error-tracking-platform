"""Incident lifecycle manager."""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from processing.normalization import utc_now_iso

from .remediation import suggest
from .severity import normalize_severity
from .timeline import add_event

VALID_STATUSES = ["OPEN", "INVESTIGATING", "MITIGATED", "RESOLVED"]


class IncidentManager:
    def __init__(self, db):
        self.db = db

    def list(self) -> List[Dict[str, Any]]:
        return self.db.get_collection("incidents")

    def get(self, incident_id: str) -> Dict[str, Any]:
        return self.db.find_by_id("incidents", incident_id)

    def create_from_alert(self, alert: Dict[str, Any]) -> Dict[str, Any]:
        now = utc_now_iso()
        incident = {
            "id": "inc-{}".format(uuid.uuid4().hex[:10]),
            "title": "Incident: {}".format(alert.get("rule")),
            "severity": normalize_severity(str(alert.get("severity", "HIGH"))),
            "status": "OPEN",
            "project": alert.get("project", "default"),
            "created": now,
            "updated": now,
            "owner": "unassigned",
            "alert_id": alert.get("id"),
            "timeline": add_event([], "CREATED", "Auto-created from alert {}".format(alert.get("id"))),
            "remediation": [],
        }
        incident["remediation"] = suggest(incident)
        return self.db.append("incidents", incident)

    def transition(self, incident_id: str, status: str, owner: Optional[str] = None) -> Dict[str, Any]:
        status = status.upper()
        if status not in VALID_STATUSES:
            raise ValueError("Invalid incident status: {}".format(status))
        incident = self.get(incident_id)
        timeline = add_event(incident.get("timeline") or [], status, "Status set to {}".format(status))
        updates = {"status": status, "updated": utc_now_iso(), "timeline": timeline}
        if owner:
            updates["owner"] = owner
        return self.db.update_item("incidents", incident_id, updates)

    def resolve(self, incident_id: str) -> Dict[str, Any]:
        return self.transition(incident_id, "RESOLVED")
