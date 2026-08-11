#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
echo "Running coverage-py trigger fixture in $ROOT"
python run_coverage_py.py
