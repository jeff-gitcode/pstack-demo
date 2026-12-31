# 08 — Verification

Run from the repository root.

## Default gate (model-free)

```bash
uv run pytest -q
uv run python scripts/probe_target.py
RESULTS_DIR=results/final bash scripts/run_evals.sh
uv run python scripts/prepare_regression_demo.py
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json
```

Observed: `171 passed, 2 deselected`; probe `32/32`; gate exit `0` with exact marker and suite `11/11`; faulted exit `1`; reverted exit `0`.

## Level B and optional layers

```bash
JOURNEY_ALLURE_DIR=results/allure-results npm run e2e
npm run allure
npm run verify:allure
uv run python scripts/journey_video.py
uv run python scripts/verify_video.py
uv run python scripts/journey_video.py --post-only
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py
uv run pytest -m live evals/test_live.py -q
npm run promptfoo
uv run python scripts/probe_mcp.py
codegraph status .
gitnexus status
```

Observed: E2E `4 passed`; Allure reports + Trace Viewer verified; video `16/16` + post-only pass; live probe `7/7`, workflow pass, live tests `2 passed`; Promptfoo `5/5`; MCP `10/10`; CodeGraph `60/674/1561`; GitNexus `133/1136/1834`; wiki status `10 Markdown pages + HTML viewer generated (200.4s)`.

Hosted CI for the integrated change set: `run 52971062758 on code-bearing `cc89e12`: success (offline + e2e-allure)`. The default gate never runs browser, model, Promptfoo, or media layers.
