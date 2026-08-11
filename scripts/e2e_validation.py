"""End-to-end observability validation against a running platform."""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def req(method: str, url: str, payload=None):
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=10) as resp:
        body = resp.read().decode("utf-8")
        return resp.status, json.loads(body) if body else {}


def check(name: str, condition: bool, detail: str = "") -> bool:
    print(("PASS" if condition else "FAIL"), name, detail)
    return condition


def main() -> int:
    api = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
    dash = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8081"
    results = []

    # wait briefly for services
    for _ in range(20):
        try:
            req("GET", api + "/health")
            break
        except Exception:
            time.sleep(0.5)

    try:
        status, health = req("GET", api + "/health")
        results.append(check("health", status == 200 and health.get("backend") == "running", str(health)))
        status, root = req("GET", api + "/")
        results.append(check("root", status == 200 and "branch" in root, str(root)))

        status, err = req(
            "POST",
            api + "/errors",
            {
                "error_type": "ValueError",
                "message": "Sample observability validation failure",
                "stack_trace": "Traceback...\nValueError: Sample observability validation failure",
                "project": "checkout-service",
                "environment": "production",
                "severity": "CRITICAL",
            },
        )
        results.append(check("error_ingest", status in (200, 201) and err.get("error", {}).get("fingerprint"), str(err)))

        status, log = req(
            "POST",
            api + "/logs",
            {"level": "ERROR", "message": "e2e log", "project": "checkout-service", "service": "checkout-service"},
        )
        results.append(check("log_ingest", status in (200, 201), str(log)))

        status, metric = req("POST", api + "/metrics", {"name": "e2e.metric", "value": 1, "service": "api"})
        results.append(check("metric_ingest", status in (200, 201), str(metric)))

        status, trace = req("POST", api + "/traces", {"request": "GET /e2e", "service": "api", "duration": 11})
        results.append(check("trace_ingest", status in (200, 201), str(trace)))

        status, event = req("POST", api + "/events", {"event_type": "e2e", "project": "checkout-service"})
        results.append(check("event_ingest", status in (200, 201), str(event)))

        status, errors = req("GET", api + "/errors")
        results.append(check("errors_list", status == 200 and len(errors.get("errors", [])) >= 1))
        status, alerts = req("GET", api + "/alerts")
        results.append(check("alerts", status == 200 and len(alerts.get("alerts", [])) >= 1, str(len(alerts.get("alerts", [])))))
        status, incidents = req("GET", api + "/incidents")
        results.append(
            check("incidents", status == 200 and len(incidents.get("incidents", [])) >= 1, str(len(incidents.get("incidents", []))))
        )

        for path in ("/logs", "/metrics", "/traces", "/events", "/projects", "/overview"):
            status, _ = req("GET", api + path)
            results.append(check("get " + path, status == 200))

        dash_ok = False
        try:
            with urllib.request.urlopen(dash + "/", timeout=5) as resp:
                html = resp.read().decode("utf-8", errors="ignore")
                dash_ok = resp.status == 200 and "Observability / Error Tracking Platform" in html
        except Exception as exc:  # noqa: BLE001
            print("FAIL dashboard", exc)
        results.append(check("dashboard", dash_ok, dash))
    except Exception as exc:  # noqa: BLE001
        print("FAIL e2e exception", exc)
        results.append(False)

    passed = all(results)
    print("E2E:", "PASS" if passed else "FAIL", "({}/{})".format(sum(1 for r in results if r), len(results)))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
