#!/usr/bin/env python3
"""Start backend and frontend with strict FE/BE version validation."""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))

from version_utils import print_validation_banner, validate_versions  # noqa: E402


def wait_url(url: str, timeout: float = 20.0) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False


def main() -> int:
    report = print_validation_banner(validate_versions(fail_fast=False))
    if not report["passed"]:
        print("FAIL FAST: refusing to start with incorrect Python versions")
        return 1

    fe_exe = str(report["fe_exe"])
    be_exe = str(report["be_exe"])

    # Optional build markers
    fe_dist = ROOT / "frontend_python" / "dist"
    be_dist = ROOT / "backend_python" / "dist"
    fe_build = "PASS" if fe_dist.exists() and any(fe_dist.iterdir()) else "SKIPPED"
    be_build = "PASS" if be_dist.exists() and any(be_dist.iterdir()) else "SKIPPED"

    be_env = os.environ.copy()
    be_env["PYTHONPATH"] = os.pathsep.join(
        [str(ROOT), str(ROOT / "backend_python" / "src"), str(ROOT / "scripts")]
    )
    fe_env = os.environ.copy()
    fe_env["PYTHONPATH"] = str(ROOT / "frontend_python" / "src")

    be_proc = subprocess.Popen([be_exe, "-m", "backend.server"], cwd=str(ROOT / "backend_python" / "src"), env=be_env)
    fe_proc = subprocess.Popen(
        [fe_exe, "-m", "frontend.cli", "serve"],
        cwd=str(ROOT / "frontend_python" / "src"),
        env=fe_env,
    )

    api_url = "http://127.0.0.1:8080/"
    health_url = "http://127.0.0.1:8080/health"
    dash_url = "http://127.0.0.1:8081/"

    be_ok = wait_url(health_url)
    fe_ok = wait_url(dash_url)

    print("")
    print("===============================================")
    print(" Observability / Error Tracking Platform")
    print("===============================================")
    print("")
    print("Branch:")
    print(report["branch"])
    print("")
    print("Frontend Python: {}".format(report["actual_fe"]))
    print("Backend Python:  {}".format(report["actual_be"]))
    print("")
    print("Version Validation: {}".format(report["status"]))
    print("Frontend Build: {}".format(fe_build))
    print("Backend Build: {}".format(be_build))
    print("")
    print("Backend: {}".format("RUNNING" if be_ok else "FAILED"))
    print("Frontend: {}".format("RUNNING" if fe_ok else "FAILED"))
    print("")
    print("Dashboard:")
    print(dash_url if fe_ok else "(unavailable)")
    print("")
    print("API:")
    print(api_url if be_ok else "(unavailable)")
    print("")
    print("Health:")
    print(health_url if be_ok else "(unavailable)")
    print("===============================================")

    if not (be_ok and fe_ok):
        be_proc.terminate()
        fe_proc.terminate()
        return 1

    def _stop(*_args):
        be_proc.terminate()
        fe_proc.terminate()

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    while True:
        if be_proc.poll() is not None or fe_proc.poll() is not None:
            break
        time.sleep(1)
    _stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
