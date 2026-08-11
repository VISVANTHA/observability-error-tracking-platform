#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
echo "Running radon-lizard trigger fixture in $ROOT"
python run_radon_lizard.py
