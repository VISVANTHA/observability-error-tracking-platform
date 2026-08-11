"""Central platform wiring for managers, storage, alerts, and incidents."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .storage import (
    REPO_ROOT,
    Database,
    ErrorStore,
    EventStore,
    LogStore,
    MetricStore,
    TraceStore,
)

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from alerts.evaluator import evaluate_rules  # noqa: E402
from alerts.notification_manager import NotificationManager  # noqa: E402
from alerts.rules import load_rules  # noqa: E402
from incidents.incident_manager import IncidentManager  # noqa: E402
from ingestion.error_ingestion import ingest_error  # noqa: E402
from ingestion.event_ingestion import ingest_event  # noqa: E402
from ingestion.log_ingestion import ingest_log  # noqa: E402
from ingestion.metric_ingestion import ingest_metric  # noqa: E402
from ingestion.trace_ingestion import ingest_trace  # noqa: E402
from version_utils import load_configured_versions, validate_versions  # noqa: E402


def _read_yaml_simple(path: Path) -> Dict[str, Any]:
    data: Dict[str, Any] = {}
    if not path.exists():
        return data
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.strip().startswith("#") or ":" not in line:
            continue
        key, _, value = line.partition(":")
        value = value.strip().strip('"').strip("'")
        if value.lower() in ("true", "false"):
            data[key.strip()] = value.lower() == "true"
        elif value.isdigit():
            data[key.strip()] = int(value)
        else:
            data[key.strip()] = value
    return data


class Platform:
    def __init__(self, data_dir: Optional[Path] = None, seed: Optional[bool] = None):
        cfg = _read_yaml_simple(REPO_ROOT / "configs" / "application.yaml")
        self.config = cfg
        default_data = REPO_ROOT / cfg.get("data_dir", "data")
        self.data_dir = Path(data_dir or default_data)
        self.db = Database(self.data_dir)
        self.errors = ErrorStore(self.db)
        self.logs = LogStore(self.db)
        self.metrics = MetricStore(self.db)
        self.traces = TraceStore(self.db)
        self.events = EventStore(self.db)
        self.incidents = IncidentManager(self.db)
        self.notifier = NotificationManager()
        self.rules = load_rules(REPO_ROOT / "configs" / "alert_rules.yaml")
        self.version_report = validate_versions(fail_fast=False)
        self._ensure_projects()
        # Auto-seed only for the default runtime data dir (not pytest temp dirs).
        should_seed = cfg.get("seed_on_start", True) if seed is None else seed
        if should_seed and self.data_dir.resolve() == default_data.resolve() and not self.errors.list():
            self.seed_from_fixtures()

    def _ensure_projects(self) -> None:
        if self.db.get_collection("projects"):
            return
        path = REPO_ROOT / "projects" / "project_definitions.json"
        if path.exists():
            projects = json.loads(path.read_text(encoding="utf-8"))
            self.db.set_collection("projects", projects)

    def seed_from_fixtures(self) -> None:
        fixtures = REPO_ROOT / "fixtures"
        for name, loader in (
            ("sample_errors.json", self.ingest_error),
            ("sample_logs.json", self.ingest_log),
            ("sample_metrics.json", self.ingest_metric),
            ("sample_traces.json", self.ingest_trace),
            ("sample_events.json", self.ingest_event),
        ):
            path = fixtures / name
            if not path.exists():
                continue
            for item in json.loads(path.read_text(encoding="utf-8")):
                loader(item)

    def ingest_error(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        processed = ingest_error(payload)
        saved = self.errors.save(processed)
        alerts = evaluate_rules(self.rules, error=saved, error_count=len(self.errors.list()))
        for alert in alerts:
            self.db.append("alerts", alert)
            self.notifier.notify(alert)
            if alert.get("create_incident"):
                self.incidents.create_from_alert(alert)
        return saved

    def ingest_log(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        processed = ingest_log(payload)
        saved = self.logs.save(processed)
        alerts = evaluate_rules(self.rules, log=saved)
        for alert in alerts:
            self.db.append("alerts", alert)
            self.notifier.notify(alert)
        return saved

    def ingest_metric(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self.metrics.save(ingest_metric(payload))

    def ingest_trace(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self.traces.save(ingest_trace(payload))

    def ingest_event(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self.events.save(ingest_event(payload))

    def acknowledge_alert(self, alert_id: str) -> Dict[str, Any]:
        return self.db.update_item("alerts", alert_id, {"status": "ACKNOWLEDGED"})

    def resolve_incident(self, incident_id: str) -> Dict[str, Any]:
        return self.incidents.resolve(incident_id)

    def overview(self) -> Dict[str, Any]:
        errors = self.errors.list()
        logs = self.logs.list()
        alerts = self.db.get_collection("alerts")
        incidents = self.incidents.list()
        projects = self.db.get_collection("projects")
        meta = self.db.meta()
        req = int(meta.get("request_count", 0))
        total_ms = float(meta.get("total_response_ms", 0.0))
        return {
            "total_errors": len(errors),
            "open_errors": len([e for e in errors if str(e.get("status", "")).lower() == "open"]),
            "critical_errors": len([e for e in errors if str(e.get("severity", "")).upper() == "CRITICAL"]),
            "total_logs": len(logs),
            "error_logs": len([l for l in logs if str(l.get("level", "")).upper() in ("ERROR", "CRITICAL")]),
            "active_alerts": len([a for a in alerts if a.get("status") == "ACTIVE"]),
            "open_incidents": len([i for i in incidents if i.get("status") in ("OPEN", "INVESTIGATING")]),
            "projects": len(projects),
            "events_per_min": len(self.events.list()),
            "errors_per_min": len(errors),
            "request_count": req,
            "average_response_time": (total_ms / req) if req else 0.0,
        }

    def projects_enriched(self) -> List[Dict[str, Any]]:
        projects = self.db.get_collection("projects")
        result = []
        for project in projects:
            name = project.get("name")
            result.append(
                {
                    **project,
                    "errors": len([e for e in self.errors.list() if e.get("project") == name]),
                    "alerts": len([a for a in self.db.get_collection("alerts") if a.get("project") == name]),
                    "incidents": len([i for i in self.incidents.list() if i.get("project") == name]),
                }
            )
        return result

    def root_info(self) -> Dict[str, Any]:
        versions = load_configured_versions()
        report = validate_versions(fail_fast=False)
        return {
            "application": "Observability / Error Tracking Platform",
            "status": "running",
            "frontend_python": versions["fe"],
            "backend_python": "{}.{}".format(*__import__("sys").version_info[:2]),
            "backend_python_full": "{}.{}.{}".format(*__import__("sys").version_info[:3]),
            "branch": versions["branch"],
            "version_validation": report["status"],
        }

    def health(self) -> Dict[str, Any]:
        report = validate_versions(fail_fast=False)
        storage_ok = self.data_dir.exists()
        return {
            "status": "healthy" if storage_ok and report["passed"] else "degraded",
            "backend": "running",
            "storage": "available" if storage_ok else "unavailable",
            "version_validation": "passed" if report["passed"] else "failed",
            "branch": report["branch"],
            "frontend_python": report["actual_fe"],
            "backend_python": report["actual_be"],
        }


_PLATFORM: Optional[Platform] = None


def get_platform() -> Platform:
    global _PLATFORM
    if _PLATFORM is None:
        _PLATFORM = Platform()
    return _PLATFORM
