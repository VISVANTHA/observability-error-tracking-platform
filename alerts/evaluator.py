"""Evaluate alert rules against telemetry."""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from processing.normalization import utc_now_iso


def evaluate_rules(
    rules: List[Dict[str, Any]],
    *,
    error: Optional[Dict[str, Any]] = None,
    log: Optional[Dict[str, Any]] = None,
    error_count: int = 0,
) -> List[Dict[str, Any]]:
    triggered: List[Dict[str, Any]] = []
    for rule in rules:
        condition = rule.get("condition") or {}
        ctype = condition.get("type")
        cvalue = condition.get("value")
        hit = False
        project = "default"
        if ctype == "error_severity" and error:
            hit = str(error.get("severity", "")).upper() == str(cvalue).upper()
            project = error.get("project", "default")
        elif ctype == "error_count_gte":
            hit = error_count >= int(cvalue)
            if error:
                project = error.get("project", "default")
        elif ctype == "log_level" and log:
            hit = str(log.get("level", "")).upper() == str(cvalue).upper()
            project = log.get("project", "default")
        if hit:
            triggered.append(
                {
                    "id": "al-{}".format(uuid.uuid4().hex[:10]),
                    "rule": rule.get("name") or rule.get("id"),
                    "rule_id": rule.get("id"),
                    "severity": rule.get("severity", "MEDIUM"),
                    "status": "ACTIVE",
                    "triggered_at": utc_now_iso(),
                    "project": project,
                    "condition": "{}={}".format(ctype, cvalue),
                    "create_incident": bool(rule.get("create_incident")),
                }
            )
    return triggered
