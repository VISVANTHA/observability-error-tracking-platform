#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
echo "Running pip-audit trigger fixture in $ROOT"
python run_pip_audit.py
