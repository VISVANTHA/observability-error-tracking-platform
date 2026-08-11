"""Generate a test log via the backend API."""

from __future__ import annotations

import json
import sys
import urllib.request


def main() -> int:
    api = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
    payload = {
        "level": "ERROR",
        "message": "Generated test log for observability validation",
        "service": "checkout-service",
        "project": "checkout-service",
        "trace_id": "tr-validation",
        "request_id": "req-validation",
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        api.rstrip("/") + "/logs",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        print(resp.read().decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
