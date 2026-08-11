#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
echo "Running coverage-py-beniget trigger fixture in $ROOT"
python run_coverage_py_beniget.py
