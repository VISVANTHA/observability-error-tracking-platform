"""Serve the HTML observability dashboard."""

from __future__ import annotations

import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import urlparse

from .api_client import ApiClient

WEB_DIR = Path(__file__).resolve().parent / "web"
REPO_ROOT = Path(__file__).resolve().parents[3]


def _load_config() -> dict:
    cfg = {
        "frontend_host": "127.0.0.1",
        "frontend_port": 8081,
        "backend_host": "127.0.0.1",
        "backend_port": 8080,
        "frontend_python": "3.9",
        "backend_python": "3.10",
        "branch": "Python_FE3.9_BE3.10",
    }
    path = REPO_ROOT / "configs" / "application.yaml"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if ":" not in line or line.strip().startswith("#"):
                continue
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key in cfg:
                cfg[key] = int(value) if key.endswith("_port") else value
    return cfg


class DashboardHandler(SimpleHTTPRequestHandler):
    config = _load_config()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_GET(self):  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            return self._send_file("index.html", "text/html; charset=utf-8")
        if parsed.path == "/styles.css":
            return self._send_file("styles.css", "text/css; charset=utf-8")
        if parsed.path == "/app.js":
            return self._send_file("app.js", "application/javascript; charset=utf-8")
        if parsed.path == "/config.js":
            return self._send_config_js()
        if parsed.path == "/frontend/health":
            return self._send_json({"status": "ok", "frontend": "running"})
        return super().do_GET()

    def _send_file(self, name: str, content_type: str) -> None:
        data = (WEB_DIR / name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _send_config_js(self) -> None:
        cfg = self.config
        api_base = "http://{}:{}".format(cfg["backend_host"], cfg["backend_port"])
        payload = {
            "apiBase": api_base,
            "branch": cfg.get("branch"),
            "frontendPython": "{}.{}.{}".format(*sys.version_info[:3]),
            "backendPython": cfg.get("backend_python"),
        }
        body = "window.OBSERVABILITY_CONFIG = {};\n".format(json.dumps(payload)).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/javascript; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:
        sys.stdout.write("[frontend] %s - %s\n" % (self.address_string(), fmt % args))


def create_server(host: Optional[str] = None, port: Optional[int] = None) -> ThreadingHTTPServer:
    cfg = _load_config()
    host = host or cfg["frontend_host"]
    port = port or int(cfg["frontend_port"])
    DashboardHandler.config = cfg
    return ThreadingHTTPServer((host, port), DashboardHandler)


def backend_status(api_base: Optional[str] = None) -> dict:
    cfg = _load_config()
    base = api_base or "http://{}:{}".format(cfg["backend_host"], cfg["backend_port"])
    client = ApiClient(base)
    try:
        return {"connected": client.connected(), "health": client.health(), "root": client.root()}
    except Exception as exc:  # noqa: BLE001
        return {"connected": False, "error": str(exc)}


def main(host: Optional[str] = None, port: Optional[int] = None) -> int:
    cfg = _load_config()
    host = host or cfg["frontend_host"]
    port = port or int(cfg["frontend_port"])
    server = create_server(host, port)
    print("Frontend dashboard listening on http://{}:{}/".format(host, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nFrontend stopped")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
