"""Remediation suggestions for incidents."""

from __future__ import annotations

from typing import Any, Dict, List


def suggest(incident: Dict[str, Any]) -> List[str]:
    severity = str(incident.get("severity", "")).upper()
    suggestions = [
        "Inspect related errors and stack traces in the dashboard",
        "Verify recent deployments for the affected project",
        "Acknowledge related alerts and assign an owner",
    ]
    if severity in ("HIGH", "CRITICAL"):
        suggestions.insert(0, "Page on-call and begin INVESTIGATING status immediately")
    return suggestions
