#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

RESULTS_DIR="${RESULTS_DIR:-results/final}"
export RESULTS_DIR
export PSTACK_MODE="deterministic"
unset DEMO_FAULT || true
mkdir -p "$RESULTS_DIR"

echo "== offline tests =="
uv run pytest -q

echo "== target probe =="
uv run python scripts/probe_target.py

echo "== deterministic scenario suite =="
uv run python scripts/run_suite.py --export "$RESULTS_DIR/run_export.json"

echo "== markdown validation =="
uv run python scripts/validate_markdown.py

echo "== all demo gates passed =="
