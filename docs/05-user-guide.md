# 05 — User Guide

## CLI (default gate)

```bash
uv run python -m pstack_poc catalog
uv run python -m pstack_poc plan --request data/examples/feature_plan.json
uv run python -m pstack_poc verify --request data/examples/verified_completion.json
uv run python -m pstack_poc verify --request data/examples/unverified_completion.json  # BLOCK exit 3
```

## Dashboard (Level B)

```bash
uv run python ui/app.py
# open http://127.0.0.1:8765
```

The dashboard has four tabs: Catalog & Probe, Plan, Verify, Regression. Every button invokes a real CLI/script subprocess. `PSTACK_UI_PORT` overrides the port.

## Browser evidence

```bash
JOURNEY_ALLURE_DIR=results/allure-results npm run e2e
npm run allure
npm run verify:allure
```

The verify step opens the single-file report via `file://`, the directory report via HTTP, and a real trace in Playwright Trace Viewer; screenshots and summary are written to `results/allure-verification/`.

## Video/GIF

```bash
uv run python scripts/journey_video.py
uv run python scripts/verify_video.py
# rebuild captions/mux/GIF from raw + audio:
uv run python scripts/journey_video.py --post-only
```

## Optional live model, Promptfoo, MCP

```bash
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py
uv run pytest -m live evals/test_live.py -q
npm run promptfoo
uv run python scripts/probe_mcp.py
```

Live model outputs never override deterministic `PASS`/`BLOCK`; Promptfoo uses the local provider and `--no-cache --no-share`; MCP exposes `catalog`, `plan_task`, `verify_completion`.
