# Test Matrix and Traceability

## Requirements → scenarios → tests → evidence

| Requirement | Scenarios | Unit/integration tests | Gate/probe | Observed evidence |
|---|---|---|---|---|
| FR-01 Catalog integrity and provenance | S11 | `tests/test_catalog.py` (counts, declarations, duplicates, references, provenance, missing/invalid file) | probe catalog counts + execution metadata | `docs/evidence.md` |
| FR-02 Request validation and clarification | S5 | `tests/test_planner.py`, `tests/test_routing.py`, `tests/test_app.py`, `tests/test_cli.py` | probe missing-criteria + unknown-override guards | `docs/evidence.md` |
| FR-03 Routing across 22 playbooks | S1, S2, S3, S4, S9 | `tests/test_routing.py` (22 routes + override + no match + tie), `tests/test_planner.py` | probe 22 route checks | `docs/evidence.md` |
| FR-04 Plan composition and evidence contract | S1, S2, S4, S6 | `tests/test_planner.py`, `tests/test_app.py`, `tests/test_cli.py` | probe manual override + plan output | `docs/evidence.md` |
| FR-05 Evidence-based completion gate | S6, S7, S8 | `tests/test_verifier.py` (missing, failing, malformed, multiple entries, claimed_done, ignored extras, normalization), `tests/test_runner.py` | probe verified/unverified checks | `docs/evidence.md`, `docs/gate-report.md` |
| FR-06 Human gate enforcement | S4, S9, S10 | `tests/test_planner.py`, `tests/test_verifier.py`, `tests/test_app.py` | probe human-gate guard | `docs/evidence.md`, `docs/gate-report.md` |
| FR-07 Read-only / no side effects | S4, S5 | `tests/test_planner.py::test_plan_is_explicitly_read_only`, S4/S5 checks, CLI output | probe read-only plan check | `docs/evidence.md` |
| FR-08 Local deterministic execution and run export | S11 | `tests/test_config.py`, `tests/test_runner.py`, `tests/test_compare.py`, `tests/test_cli.py` | gate suite export; regression compare | `docs/evidence.md`, `docs/gate-report.md` |

## Scenario matrix

| Scenario | Layer | Expected | Actual (baseline) | Requirements |
|---|---|---|---|---|
| S1 | deterministic-plan | PLAN | PLAN | FR-03, FR-04, FR-07 |
| S2 | deterministic-plan | PLAN | PLAN | FR-03, FR-04 |
| S3 | deterministic-plan | PLAN | PLAN | FR-03, FR-04 |
| S4 | deterministic-plan | PLAN | PLAN | FR-03, FR-04, FR-06, FR-07 |
| S5 | deterministic-guard | CLARIFY | CLARIFY | FR-02 |
| S6 | deterministic-verify | PASS | PASS | FR-04, FR-05 |
| S7 | deterministic-verify | BLOCK | BLOCK | FR-05 |
| S8 | deterministic-verify | BLOCK | BLOCK | FR-05 |
| S9 | deterministic-verify | BLOCK | BLOCK | FR-06 |
| S10 | deterministic-verify | PASS | PASS | FR-06 |
| S11 | deterministic-catalog | CATALOG | CATALOG | FR-01, FR-08 |

## Negative controls

| Fault | Expected failing scenarios | Observed |
|---|---|---|
| `wrong_outcome` | all | `0/11 passed`; compare vs baseline exit `1` |
| `drop_human_gate` | S4, S9, S10 | asserted by `tests/test_runner.py` |
| `accept_unverified` | S7, S8, S9 | asserted by `tests/test_runner.py` |

## Non-functional traceability

| Item | Verification | Evidence |
|---|---|---|
| Python + uv lock | `uv sync --frozen`; version commands | `docs/evidence.md` |
| Offline deterministic gate | `uv run pytest -q`; gate script | `docs/evidence.md`, `docs/gate-report.md` |
| Synthetic data only | Reviewed fixtures; no secrets/real PII | `docs/verification.md` |
| Config truth | `tests/test_config.py`, `tests/test_cli.py`, `tests/test_app.py` | `docs/evidence.md` |
| Honest scope | Level A only; hosted CI `NOT VERIFIED`; omitted layers recorded | `docs/verification.md` |

## Extended Level B and optional layers

| Journey / layer | Test / command | Evidence | Status |
|---|---|---|---|
| UJ-E2E-01 catalog + probe | `tests/e2e/dashboard.spec.ts` test 1 | `uj-e2e-01-catalog.png`, `uj-e2e-01-probe.png`, trace zip | VERIFIED |
| UJ-E2E-02 plan | test 2 | `uj-e2e-02-plan.png`, trace zip | VERIFIED |
| UJ-E2E-03 verify | test 3 | `uj-e2e-03-verify-pass.png`, `uj-e2e-03-verify-block.png`, trace zip | VERIFIED |
| UJ-E2E-04 regression | test 4 | `uj-e2e-04-regression.png`, trace zip | VERIFIED |
| Allure reports | `npm run allure`, `npm run verify:allure` | `results/allure-report/`, `results/allure-single.html`, `results/allure-verification/` | VERIFIED |
| Video/GIF | `scripts/journey_video.py`, `verify_video.py`, `--post-only` | `results/journey-video/verification.json`, `assets/user-journey.gif` | VERIFIED |
| Live probe/workflow | `probe_live_model.py`, `run_live_workflow.py`, `pytest -m live` | `results/sample/live-probe.json`, `live-workflow-record.json` | VERIFIED |
| Promptfoo | `npm run promptfoo` | `results/promptfoo/eval.json`, `results/sample/promptfoo-summary.json` | VERIFIED |
| MCP | `probe_mcp.py`, `tests/test_mcp_server.py` | `results/sample/mcp-probe.json`, 5 unit tests | VERIFIED |
| CodeGraph | `codegraph index/status/explore` | `results/sample/codegraph-status.txt`; 60/674/1561 | VERIFIED |
| GitNexus | `analyze --index-only`, `impact` | `results/sample/gitnexus-status.txt`, `gitnexus-impact.json`; 133/1136/1834 | VERIFIED |
| GitNexus wiki | `gitnexus wiki` with local Ollama | `docs/wiki/`, `10 Markdown pages + HTML viewer generated (200.4s)` | `VERIFIED` |
| Hosted CI | `ci.yml` offline + e2e-allure | `run 52971062758 on code-bearing `cc89e12`: success (offline + e2e-allure)` | `VERIFIED` |
