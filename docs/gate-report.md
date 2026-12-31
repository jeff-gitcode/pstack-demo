# Gate Report

Observed from the integrated Level B + optional-layer working tree on 2026-12-31.

## Default Level A gate (model-free)

| Gate | Criteria | Observed outcome | Status |
|---|---|---|---|
| Offline tests | `uv run pytest -q` exits `0` | `171 passed, 2 deselected` | PASS |
| Target probe | Catalog, 22 routes, guards | `32/32 checks passed` | PASS |
| Scenario suite | All 11 deterministic scenarios pass | `11/11 passed` | PASS |
| Markdown validation | Links, tables, fences, placeholders valid | 63 files passed | PASS |
| One-command gate | exit `0`; exact final marker | exit `0`; `== all demo gates passed ==` | PASS |
| Faulted regression | Compare exits `1` | 11 pass-to-fail regressions; exit `1` | PASS |
| Reverted regression | Compare exits `0` | `OK: no regression (tolerance=0.05)` | PASS |

## Level B and optional layers (separate from default gate)

| Layer | Command | Observed outcome | Status |
|---|---|---|---|
| Dashboard API | `uv run pytest -q tests/test_ui.py tests/test_config.py` | health/catalog/plan/verify/regression endpoints pass | VERIFIED |
| Playwright E2E | `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e` | `4 passed (13.9s)`; 6 screenshots; 4 traces | PASS |
| Allure reports | `npm run allure && npm run verify:allure` | directory + single-file `2,632,425 bytes`; `file://` + HTTP verified; Trace Viewer opened; 4 passed/4 traces | PASS |
| Video/GIF | `uv run python scripts/journey_video.py && uv run python scripts/verify_video.py` | 90.84s video; 12 captions; `16/16`; GIF 3.8 MB; `--post-only` pass | PASS |
| Live probe/workflow | `scripts/probe_live_model.py`; `scripts/run_live_workflow.py` | probe `7/7`; workflow passed 15.47s; gates still BLOCK/PASS correctly | PASS |
| Marker-live tests | `uv run pytest -m live evals/test_live.py -q` | `2 passed in 23.92s` | PASS |
| Promptfoo | `npm run promptfoo` | 5/5 passed, 0 failed/errors; 29s; 354 completion tokens | PASS |
| MCP server | `uv run python scripts/probe_mcp.py`; `pytest tests/test_mcp_server.py` | probe `10/10`; unit tests `5 passed` | PASS |
| CodeGraph | `codegraph status .`; `codegraph explore ...` | 60 files, 674 nodes, 1,561 edges; index current | PASS |
| GitNexus | `gitnexus status`; `gitnexus impact run_target --direction upstream` | 133 covered files, 1,136 nodes, 1,834 edges; impact LOW/3 | PASS |
| GitNexus wiki | `gitnexus wiki ... --provider openai --model qwen2.5:7b --base-url http://127.0.0.1:11434/v1` | `10 Markdown pages + HTML viewer generated (200.4s)` | `VERIFIED` |
| Hosted CI — integrated tree | `.github/workflows/ci.yml` (`offline` + `e2e-allure`) | `run 52971062758 on code-bearing `cc89e12`: success (offline + e2e-allure)` | `VERIFIED` |

## Exact default gate command

```bash
RESULTS_DIR=results/final bash scripts/run_evals.sh
```

Final line:

```text
== all demo gates passed ==
```

The default gate stays model-free/offline. E2E, Allure, video, live-model, Promptfoo, MCP, and wiki commands are separate evidence-layer entry points. Exact commands, durations, exits, and artifacts are in [`docs/evidence.md`](evidence.md); scope rationale is in [`docs/build-contract.md`](build-contract.md).
