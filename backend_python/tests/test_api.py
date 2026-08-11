"""Backend API tests."""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from backend.api import API  # noqa: E402
from backend.platform_app import Platform  # noqa: E402
import backend.platform_app as platform_app  # noqa: E402


def _fresh_platform(tmp_path):
    platform_app._PLATFORM = Platform(data_dir=tmp_path / "data")
    return platform_app._PLATFORM


def test_root_and_health(tmp_path):
    _fresh_platform(tmp_path)
    api = API()
    status, root = api.handle("GET", "/", {}, None)
    assert status == 200
    assert root["application"].startswith("Observability")
    assert "frontend_python" in root
    assert "backend_python" in root
    status, health = api.handle("GET", "/health", {}, None)
    assert status == 200
    assert health["backend"] == "running"
    assert health["storage"] == "available"


def test_error_ingestion_and_retrieval(tmp_path):
    _fresh_platform(tmp_path)
    api = API()
    status, payload = api.handle(
        "POST",
        "/errors",
        {},
        {
            "error_type": "ValueError",
            "message": "Sample observability validation failure",
            "stack_trace": "Traceback...",
            "project": "checkout-service",
            "environment": "production",
            "severity": "CRITICAL",
        },
    )
    assert status == 201
    err = payload["error"]
    assert err["fingerprint"]
    assert err["occurrences"] >= 1
    status, listing = api.handle("GET", "/errors", {}, None)
    assert status == 200
    assert len(listing["errors"]) >= 1
    status, one = api.handle("GET", "/errors/{}".format(err["id"]), {}, None)
    assert status == 200
    assert one["error"]["id"] == err["id"]


def test_logs_metrics_traces_events_projects(tmp_path):
    _fresh_platform(tmp_path)
    api = API()
    assert api.handle("POST", "/logs", {}, {"level": "ERROR", "message": "boom", "project": "p"})[0] == 201
    assert api.handle("POST", "/metrics", {}, {"name": "x", "value": 1})[0] == 201
    assert api.handle("POST", "/traces", {}, {"request": "GET /", "service": "api"})[0] == 201
    assert api.handle("POST", "/events", {}, {"event_type": "test"})[0] == 201
    assert api.handle("GET", "/logs", {}, None)[0] == 200
    assert api.handle("GET", "/metrics", {}, None)[0] == 200
    assert api.handle("GET", "/traces", {}, None)[0] == 200
    assert api.handle("GET", "/events", {}, None)[0] == 200
    assert api.handle("GET", "/projects", {}, None)[0] == 200
    assert api.handle("GET", "/alerts", {}, None)[0] == 200
    assert api.handle("GET", "/incidents", {}, None)[0] == 200
