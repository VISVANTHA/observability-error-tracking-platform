"""HTTP API handlers for the observability backend."""

from __future__ import annotations

import json
import time
from typing import Any, Dict, Optional, Tuple
from urllib.parse import parse_qs

from .alert_manager import AlertManager
from .error_manager import ErrorManager
from .event_manager import EventManager
from .incident_manager import IncidentManagerFacade
from .log_manager import LogManager
from .metric_manager import MetricManager
from .platform_app import get_platform
from .project_manager import ProjectManager
from .trace_manager import TraceManager


class API:
    def __init__(self):
        self.errors = ErrorManager()
        self.logs = LogManager()
        self.metrics = MetricManager()
        self.traces = TraceManager()
        self.events = EventManager()
        self.alerts = AlertManager()
        self.incidents = IncidentManagerFacade()
        self.projects = ProjectManager()

    def handle(
        self,
        method: str,
        path: str,
        query: Dict[str, Any],
        body: Optional[Dict[str, Any]] = None,
    ) -> Tuple[int, Dict[str, Any]]:
        started = time.time()
        platform = get_platform()
        try:
            status, payload = self._dispatch(method, path, query, body or {})
        except KeyError as exc:
            status, payload = 404, {"error": str(exc)}
        except ValueError as exc:
            status, payload = 400, {"error": str(exc)}
        except Exception as exc:  # noqa: BLE001
            status, payload = 500, {"error": str(exc)}
        platform.db.bump_request((time.time() - started) * 1000.0)
        return status, payload

    def _dispatch(
        self,
        method: str,
        path: str,
        query: Dict[str, Any],
        body: Dict[str, Any],
    ) -> Tuple[int, Dict[str, Any]]:
        parts = [p for p in path.split("/") if p]
        if method == "GET" and path in ("/", ""):
            return 200, get_platform().root_info()
        if method == "GET" and path == "/health":
            return 200, get_platform().health()
        if method == "GET" and path == "/overview":
            return 200, {"overview": get_platform().overview()}

        if path == "/errors":
            if method == "GET":
                return 200, {"errors": self.errors.list(query)}
            if method == "POST":
                return 201, {"error": self.errors.create(body)}
        if method == "GET" and len(parts) == 2 and parts[0] == "errors":
            return 200, {"error": self.errors.get(parts[1])}

        if path == "/logs":
            if method == "GET":
                return 200, {"logs": self.logs.list(query)}
            if method == "POST":
                return 201, {"log": self.logs.create(body)}

        if path == "/metrics":
            if method == "GET":
                return 200, {
                    "metrics": self.metrics.list(query),
                    "summary": self.metrics.summarize(),
                }
            if method == "POST":
                return 201, {"metric": self.metrics.create(body)}

        if path == "/traces":
            if method == "GET":
                return 200, {"traces": self.traces.list(query)}
            if method == "POST":
                return 201, {"trace": self.traces.create(body)}
        if method == "GET" and len(parts) == 2 and parts[0] == "traces":
            return 200, {"trace": self.traces.get(parts[1])}

        if path == "/events":
            if method == "GET":
                return 200, {"events": self.events.list(query)}
            if method == "POST":
                return 201, {"event": self.events.create(body)}

        if path == "/alerts" and method == "GET":
            return 200, {"alerts": self.alerts.list()}
        if method == "POST" and len(parts) == 3 and parts[0] == "alerts" and parts[2] == "acknowledge":
            return 200, {"alert": self.alerts.acknowledge(parts[1])}

        if path == "/incidents" and method == "GET":
            return 200, {"incidents": self.incidents.list()}
        if method == "POST" and len(parts) == 3 and parts[0] == "incidents" and parts[2] == "resolve":
            return 200, {"incident": self.incidents.resolve(parts[1])}

        if path == "/projects" and method == "GET":
            return 200, {"projects": self.projects.list()}

        return 404, {"error": "Not found", "path": path}


def parse_query(raw_query: str) -> Dict[str, Any]:
    parsed = parse_qs(raw_query or "")
    return {k: v[0] if len(v) == 1 else v for k, v in parsed.items()}


def dumps(payload: Dict[str, Any]) -> bytes:
    return json.dumps(payload, indent=2, default=str).encode("utf-8")
