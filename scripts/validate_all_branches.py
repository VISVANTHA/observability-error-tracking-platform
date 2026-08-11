"""Validate FE/BE version pins and interpreter availability for all 20 branches."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from version_utils import ALLOWED_BRANCHES, resolve_python, actual_version, minor_version  # noqa: E402


def run(cmd):
    return subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, check=False)


def read_requires_from_git(branch: str, relpath: str) -> str:
    result = run(["git", "show", "{}:{}".format(branch, relpath)])
    if result.returncode != 0:
        return ""
    m = re.search(r'requires-python\s*=\s*"==([0-9.]+)\.\*"', result.stdout)
    return m.group(1) if m else ""


def main() -> int:
    original = run(["git", "branch", "--show-current"]).stdout.strip()
    rows = []
    ok_all = True
    print("| # | Branch | FE | BE | FE pin | BE pin | FE exe | BE exe | Status |")
    print("|---|--------|----|----|--------|--------|--------|--------|--------|")
    for idx, branch in enumerate(ALLOWED_BRANCHES, 1):
        info_m = re.match(r"Python_FE(\d+\.\d+)_BE(\d+\.\d+)", branch)
        fe, be = info_m.group(1), info_m.group(2)
        fe_pin = read_requires_from_git(branch, "frontend_python/pyproject.toml")
        be_pin = read_requires_from_git(branch, "backend_python/pyproject.toml")
        try:
            fe_exe = resolve_python(fe)
            be_exe = resolve_python(be)
            fe_act = minor_version(actual_version(fe_exe))
            be_act = minor_version(actual_version(be_exe))
            exe_ok = fe_act == fe and be_act == be
        except Exception as exc:  # noqa: BLE001
            fe_act = be_act = "ERR"
            exe_ok = False
            print("interpreter error", branch, exc, file=sys.stderr)
        pin_ok = fe_pin == fe and be_pin == be
        status = "PASS" if pin_ok and exe_ok else "FAIL"
        if status != "PASS":
            ok_all = False
        print(
            "| {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                idx, branch, fe, be, fe_pin, be_pin, fe_act, be_act, status
            )
        )
        rows.append(status)
    if original:
        run(["git", "checkout", original])
    print("\nValidated branches:", len(rows))
    print("PASS:", sum(1 for r in rows if r == "PASS"))
    print("FAIL:", sum(1 for r in rows if r == "FAIL"))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
