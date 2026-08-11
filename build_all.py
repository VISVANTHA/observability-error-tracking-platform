#!/usr/bin/env python3
"""Validate versions, build FE/BE, run tests, and E2E validation."""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))

from version_utils import print_validation_banner, resolve_python, validate_versions  # noqa: E402


def run(cmd, cwd=None, env=None) -> None:
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, cwd=str(cwd or ROOT), check=True, env=env)


def build_package(python_exe: str, package_dir: Path) -> None:
    dist = package_dir / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    run([python_exe, "-m", "pip", "install", "--upgrade", "build", "pytest", "setuptools", "wheel"])
    run([python_exe, "-m", "build"], cwd=package_dir)
    artifacts = list(dist.glob("*"))
    if not artifacts:
        raise SystemExit("No build artifacts in {}".format(dist))
    print("Build artifacts:", [a.name for a in artifacts])


def main() -> int:
    report = print_validation_banner(validate_versions(fail_fast=False))
    if not report["passed"]:
        print("FAIL FAST: version validation failed")
        return 1

    fe_exe = str(report["fe_exe"])
    be_exe = str(report["be_exe"])

    print("\n=== Frontend build ({}) ===".format(report["expected_fe"]))
    build_package(fe_exe, ROOT / "frontend_python")
    print("Frontend Build: PASS")

    print("\n=== Backend build ({}) ===".format(report["expected_be"]))
    build_package(be_exe, ROOT / "backend_python")
    print("Backend Build: PASS")

    print("\n=== Frontend tests ===")
    run([fe_exe, "-m", "pytest", "-q"], cwd=ROOT / "frontend_python")

    print("\n=== Backend tests ===")
    run([be_exe, "-m", "pytest", "-q"], cwd=ROOT / "backend_python")

    print("\n=== Start services for E2E ===")
    be_proc = subprocess.Popen(
        [be_exe, "-m", "backend.server"],
        cwd=str(ROOT / "backend_python" / "src"),
        env={**dict(**{k: v for k, v in __import__("os").environ.items()}), "PYTHONPATH": str(ROOT) + __import__("os").pathsep + str(ROOT / "backend_python" / "src") + __import__("os").pathsep + str(ROOT / "scripts")},
    )
    fe_proc = subprocess.Popen(
        [fe_exe, "-m", "frontend.cli", "serve"],
        cwd=str(ROOT / "frontend_python" / "src"),
        env={**dict(**{k: v for k, v in __import__("os").environ.items()}), "PYTHONPATH": str(ROOT / "frontend_python" / "src")},
    )
    try:
        time.sleep(2)
        run([sys.executable, str(ROOT / "scripts" / "e2e_validation.py")])
        print("E2E: PASS")
    finally:
        be_proc.terminate()
        fe_proc.terminate()
        be_proc.wait(timeout=5)
        fe_proc.wait(timeout=5)
    print("\nBUILD ALL: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
