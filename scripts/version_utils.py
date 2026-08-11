"""FE/BE Python version parsing and fail-fast validation."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]

BRANCH_PATTERN = re.compile(
    r"^Python_FE(?P<fe>\d+\.\d+)_BE(?P<be>\d+\.\d+)$"
)

ALLOWED_BRANCHES = [
    "Python_FE3.9_BE3.10",
    "Python_FE3.9_BE3.11",
    "Python_FE3.9_BE3.12",
    "Python_FE3.9_BE3.13",
    "Python_FE3.10_BE3.9",
    "Python_FE3.10_BE3.11",
    "Python_FE3.10_BE3.12",
    "Python_FE3.10_BE3.13",
    "Python_FE3.11_BE3.9",
    "Python_FE3.11_BE3.10",
    "Python_FE3.11_BE3.12",
    "Python_FE3.11_BE3.13",
    "Python_FE3.12_BE3.9",
    "Python_FE3.12_BE3.10",
    "Python_FE3.12_BE3.11",
    "Python_FE3.12_BE3.13",
    "Python_FE3.13_BE3.9",
    "Python_FE3.13_BE3.10",
    "Python_FE3.13_BE3.11",
    "Python_FE3.13_BE3.12",
]


def _configured_branch_fallback() -> str:
    cfg = REPO_ROOT / "configs" / "application.yaml"
    if cfg.exists():
        for line in cfg.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("branch:"):
                value = line.split(":", 1)[1].strip().strip('"').strip("'")
                if BRANCH_PATTERN.match(value):
                    return value
    return "Python_FE3.9_BE3.10"


def get_current_branch() -> str:
    env_branch = os.environ.get("OBSERVABILITY_BRANCH")
    if env_branch and BRANCH_PATTERN.match(env_branch.strip()):
        return env_branch.strip()
    try:
        result = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        branch = (result.stdout or "").strip()
        if branch and BRANCH_PATTERN.match(branch):
            return branch
    except OSError:
        pass
    return _configured_branch_fallback()


def parse_branch(branch: Optional[str] = None) -> Dict[str, str]:
    name = branch or get_current_branch()
    match = BRANCH_PATTERN.match(name)
    if not match:
        # Fall back to configured template branch rather than crashing tooling.
        name = _configured_branch_fallback()
        match = BRANCH_PATTERN.match(name)
    if not match:
        raise ValueError(
            "Branch '{}' does not match Python_FE<FE>_BE<BE> and FE != BE".format(name)
        )
    fe = match.group("fe")
    be = match.group("be")
    if fe == be:
        raise ValueError("Same-version branch is forbidden: {}".format(name))
    return {"branch": name, "fe": fe, "be": be}


def resolve_python(version: str) -> str:
    """Resolve interpreter path for a minor version (e.g. '3.10')."""
    if os.name == "nt":
        candidates = [
            str(Path.home() / "AppData" / "Local" / "Programs" / "Python" / "Python{}".format(version.replace(".", "")) / "python.exe"),
            r"C:\Users\WELCOME\AppData\Local\Programs\Python\Python{}\python.exe".format(
                version.replace(".", "")
            ),
            r"C:\Python{}\python.exe".format(version.replace(".", "")),
        ]
        for candidate in candidates:
            if Path(candidate).exists():
                return candidate
        try:
            result = subprocess.run(
                ["py", "-V:{}".format(version), "-c", "import sys; print(sys.executable)"],
                capture_output=True,
                text=True,
                check=False,
            )
            path = (result.stdout or "").strip()
            if result.returncode == 0 and path:
                return path
        except OSError:
            pass
    else:
        for name in ("python{}".format(version), "python3.{}".format(version.split(".")[-1])):
            try:
                result = subprocess.run(
                    [name, "-c", "import sys; print(sys.executable)"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                path = (result.stdout or "").strip()
                if result.returncode == 0 and path:
                    return path
            except OSError:
                continue
    raise RuntimeError("Python {} interpreter not found".format(version))


def actual_version(python_exe: str) -> str:
    result = subprocess.run(
        [python_exe, "-c", "import sys; print('{}.{}.{}'.format(*sys.version_info[:3]))"],
        capture_output=True,
        text=True,
        check=True,
    )
    return (result.stdout or "").strip()


def minor_version(full: str) -> str:
    parts = full.split(".")
    return "{}.{}".format(parts[0], parts[1])


def validate_versions(
    expected_fe: Optional[str] = None,
    expected_be: Optional[str] = None,
    fail_fast: bool = True,
) -> Dict[str, object]:
    info = parse_branch()
    fe = expected_fe or info["fe"]
    be = expected_be or info["be"]
    fe_exe = resolve_python(fe)
    be_exe = resolve_python(be)
    actual_fe = actual_version(fe_exe)
    actual_be = actual_version(be_exe)
    fe_ok = minor_version(actual_fe) == fe
    be_ok = minor_version(actual_be) == be
    passed = fe_ok and be_ok
    report = {
        "branch": info["branch"],
        "expected_fe": fe,
        "actual_fe": actual_fe,
        "expected_be": be,
        "actual_be": actual_be,
        "fe_exe": fe_exe,
        "be_exe": be_exe,
        "passed": passed,
        "status": "PASS" if passed else "FAIL",
    }
    if fail_fast and not passed:
        raise SystemExit(
            "Version Validation: FAIL\n"
            "Expected Frontend: Python {}\nActual Frontend:   Python {}\n"
            "Expected Backend:  Python {}\nActual Backend:    Python {}".format(
                fe, actual_fe, be, actual_be
            )
        )
    return report


def print_validation_banner(report: Optional[Dict[str, object]] = None) -> Dict[str, object]:
    report = report or validate_versions(fail_fast=False)
    lines = [
        "============================================",
        "Observability / Error Tracking Platform",
        "============================================",
        "",
        "Branch:",
        str(report["branch"]),
        "",
        "Expected Frontend: Python {}".format(report["expected_fe"]),
        "Actual Frontend:   Python {}".format(report["actual_fe"]),
        "",
        "Expected Backend:  Python {}".format(report["expected_be"]),
        "Actual Backend:    Python {}".format(report["actual_be"]),
        "",
        "Version Validation: {}".format(report["status"]),
        "============================================",
    ]
    print("\n".join(lines))
    return report


def load_configured_versions() -> Dict[str, str]:
    """Read FE/BE from configs/application.yaml if present, else branch."""
    cfg = REPO_ROOT / "configs" / "application.yaml"
    fe = None
    be = None
    if cfg.exists():
        text = cfg.read_text(encoding="utf-8")
        for line in text.splitlines():
            if line.strip().startswith("frontend_python:"):
                fe = line.split(":", 1)[1].strip().strip('"').strip("'")
            if line.strip().startswith("backend_python:"):
                be = line.split(":", 1)[1].strip().strip('"').strip("'")
    info = parse_branch()
    return {
        "branch": info["branch"],
        "fe": fe or info["fe"],
        "be": be or info["be"],
    }


if __name__ == "__main__":
    print_validation_banner()
