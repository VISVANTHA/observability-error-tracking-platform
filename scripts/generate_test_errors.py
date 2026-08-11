"""Generate a validation error via the backend API or local platform."""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def post(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    api = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
    payload = {
        "error_type": "ValueError",
        "message": "Sample observability validation failure",
        "stack_trace": (
            "Traceback (most recent call last):\n"
            "  File \"validation.py\", line 10, in run\n"
            "    raise ValueError('Sample observability validation failure')\n"
            "ValueError: Sample observability validation failure"
        ),
        "project": "checkout-service",
        "environment": "production",
        "severity": "CRITICAL",
    }
    result = post(api.rstrip("/") + "/errors", payload)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
