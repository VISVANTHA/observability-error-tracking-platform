"""Create/update the exact 20 FE/BE version-combination branches."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from version_utils import ALLOWED_BRANCHES, parse_branch  # noqa: E402


def run(cmd, check=True):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, cwd=str(REPO_ROOT), check=check)


def current_branch() -> str:
    r = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    return (r.stdout or "").strip()


def apply_versions(fe: str, be: str, branch: str) -> None:
    fe_toml = REPO_ROOT / "frontend_python" / "pyproject.toml"
    be_toml = REPO_ROOT / "backend_python" / "pyproject.toml"
    app_yaml = REPO_ROOT / "configs" / "application.yaml"

    fe_text = fe_toml.read_text(encoding="utf-8")
    fe_text = re.sub(
        r'requires-python\s*=\s*"[^"]+"',
        'requires-python = "=={}.*"'.format(fe),
        fe_text,
        count=1,
    )
    fe_toml.write_text(fe_text, encoding="utf-8")

    be_text = be_toml.read_text(encoding="utf-8")
    be_text = re.sub(
        r'requires-python\s*=\s*"[^"]+"',
        'requires-python = "=={}.*"'.format(be),
        be_text,
        count=1,
    )
    be_toml.write_text(be_text, encoding="utf-8")

    yaml_text = app_yaml.read_text(encoding="utf-8")
    yaml_text = re.sub(
        r'(?m)^frontend_python:\s*.*$',
        'frontend_python: "{}"'.format(fe),
        yaml_text,
    )
    yaml_text = re.sub(
        r'(?m)^backend_python:\s*.*$',
        'backend_python: "{}"'.format(be),
        yaml_text,
    )
    yaml_text = re.sub(
        r'(?m)^branch:\s*.*$',
        'branch: "{}"'.format(branch),
        yaml_text,
    )
    app_yaml.write_text(yaml_text, encoding="utf-8")


def branch_exists(name: str) -> bool:
    r = subprocess.run(
        ["git", "show-ref", "--verify", "--quiet", "refs/heads/{}".format(name)],
        cwd=str(REPO_ROOT),
        check=False,
    )
    return r.returncode == 0


def ensure_branch(name: str) -> None:
    info = parse_branch(name)
    if branch_exists(name):
        run(["git", "checkout", name])
    else:
        run(["git", "checkout", "-b", name])
    apply_versions(info["fe"], info["be"], name)
    run(["git", "add", "frontend_python/pyproject.toml", "backend_python/pyproject.toml", "configs/application.yaml"])
    status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    if status.stdout.strip():
        run(
            [
                "git",
                "commit",
                "-m",
                "Configure FE {} / BE {} for {}".format(info["fe"], info["be"], name),
            ]
        )
    else:
        print("No version changes for {}".format(name))


def main() -> int:
    base = current_branch()
    print("Current branch:", base)
    if base not in ALLOWED_BRANCHES and base != "main":
        print("Warning: starting from unexpected branch", base)

    for name in ALLOWED_BRANCHES:
        print("\n=== {}".format(name))
        ensure_branch(name)

    # Return to first template branch
    run(["git", "checkout", ALLOWED_BRANCHES[0]])
    print("\nCreated/updated {} branches.".format(len(ALLOWED_BRANCHES)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
