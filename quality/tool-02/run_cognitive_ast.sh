#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
echo "Running cognitive-ast trigger fixture in $ROOT"
python run_cognitive_ast.py
