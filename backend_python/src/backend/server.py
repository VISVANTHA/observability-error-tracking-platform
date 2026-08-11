"""Stdlib HTTP server for the observability backend."""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import urlparse

from .api import API, dumps, parse_query

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))


def _load_host_port() -> Tuple[str, int]:
    cfg = REPO_ROOT / "configs" / "application.yaml"
    host = "127.0.0.1"
    port = 8080
    if cfg.exists():
        for line in cfg.read_text(encoding="utf-8").splitlines():
            if line.startswith("backend_host:"):
                host = line.split(":", 1)[1].strip().strip('"').strip("'")
            if line.startswith("backend_port:"):
                port = int(line.split(":", 1)[1].strip())
    return host, port


class ObservabilityHandler(BaseHTTPRequestHandler):
    api = API()

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send(self, status: int, payload: dict) -> None:
        body = dumps(payload)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        status, payload = self.api.handle("GET", parsed.path, parse_query(parsed.query), None)
        self._send(status, payload)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            self._send(400, {"error": "Invalid JSON"})
            return
        status, payload = self.api.handle("POST", parsed.path, parse_query(parsed.query), body)
        self._send(status, payload)

    def log_message(self, fmt: str, *args) -> None:
        sys.stdout.write("[backend] %s - %s\n" % (self.address_string(), fmt % args))


def create_server(host: Optional[str] = None, port: Optional[int] = None) -> ThreadingHTTPServer:
    h, p = _load_host_port()
    host = host or h
    port = port or p
    return ThreadingHTTPServer((host, port), ObservabilityHandler)


def main(argv=None) -> int:
    host, port = _load_host_port()
    if argv is None:
        argv = sys.argv[1:]
    for i, arg in enumerate(argv):
        if arg == "--host" and i + 1 < len(argv):
            host = argv[i + 1]
        if arg == "--port" and i + 1 < len(argv):
            port = int(argv[i + 1])
    server = create_server(host, port)
    print("Backend API listening on http://{}:{}/".format(host, port))
    print("Health: http://{}:{}/health".format(host, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBackend stopped")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
