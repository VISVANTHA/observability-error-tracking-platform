#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
echo "Running semgrep-bandit trigger fixture in $ROOT"
python run_semgrep_bandit.py
