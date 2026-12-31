# 07 — Hands-On Labs

## Lab 1 — Default gate and CLI

1. Run `uv sync --frozen && uv run pytest -q`.
2. Run catalog, plan, verified verify, and unverified verify; note exits `0`, `0`, `0`, `3`.
3. Run `RESULTS_DIR=results/final bash scripts/run_evals.sh` and verify the exact final marker.

## Lab 2 — Dashboard and browser evidence

1. Run `uv run python ui/app.py` and open `http://127.0.0.1:8765`.
2. Click through Catalog, Plan, Verify, Regression; observe actual CLI JSON and decisions.
3. Run `npm run e2e`, `npm run allure`, `npm run verify:allure`; inspect `results/allure-single.html` and verification screenshots.

## Lab 3 — Video re-render

1. Run `uv run python scripts/journey_video.py`.
2. Run `uv run python scripts/verify_video.py`; inspect `verification.json`.
3. Run `uv run python scripts/journey_video.py --post-only` and re-verify.

## Lab 4 — Live model guardrails

1. Start Ollama and run `uv run python scripts/probe_live_model.py`.
2. Run `uv run python scripts/run_live_workflow.py`; confirm BLOCK for missing evidence and missing approval.
3. Run `npm run promptfoo`; inspect 5/5 result file.

## Lab 5 — MCP and code intelligence

1. Pipe `initialize`, `tools/list`, and `tools/call` to `uv run python -m pstack_poc.mcp_server`.
2. Run `uv run python scripts/probe_mcp.py`.
3. Run `codegraph status .` and `gitnexus status`; inspect `docs/wiki/` and reindex after code changes.
