"""CLI entrypoint for the observability frontend."""

from __future__ import annotations

import argparse
import json
import sys

from .api_client import ApiClient
from .dashboard import backend_status, main as serve_dashboard


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Observability frontend CLI")
    sub = parser.add_subparsers(dest="command")

    serve = sub.add_parser("serve", help="Serve the HTML dashboard")
    serve.add_argument("--host", default=None)
    serve.add_argument("--port", type=int, default=None)

    health = sub.add_parser("health", help="Check backend health via API client")
    health.add_argument("--api", default="http://127.0.0.1:8080")

    status = sub.add_parser("status", help="Show frontend/backend connection status")
    status.add_argument("--api", default="http://127.0.0.1:8080")

    args = parser.parse_args(argv)
    if args.command in (None, "serve"):
        return serve_dashboard(getattr(args, "host", None), getattr(args, "port", None))
    if args.command == "health":
        client = ApiClient(args.api)
        print(json.dumps(client.health(), indent=2))
        return 0
    if args.command == "status":
        print(json.dumps(backend_status(args.api), indent=2))
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
