#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
echo "Running cosmic-ray trigger fixture in $ROOT"
python run_cosmic_ray.py
