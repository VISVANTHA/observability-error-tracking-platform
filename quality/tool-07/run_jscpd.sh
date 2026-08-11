#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
echo "Running jscpd trigger fixture in $ROOT"
python run_jscpd.py
