"""Health and API smoke checks."""

from __future__ import annotations

import json
import sys
import urllib.request


ENDPOINTS = ["/", "/health", "/errors", "/logs", "/metrics", "/traces", "/events", "/alerts", "/incidents", "/projects"]


def main() -> int:
    api = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
    ok = True
    for path in ENDPOINTS:
        url = api.rstrip("/") + path
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                print("PASS", url, "keys=", list(payload.keys())[:6])
        except Exception as exc:  # noqa: BLE001
            ok = False
            print("FAIL", url, exc)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
