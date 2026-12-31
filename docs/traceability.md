# Requirements Traceability

Final status: Level A requirements are **VERIFIED**; selected Level B and optional local layers are **VERIFIED**; new hosted CI run and wiki status are recorded in the final publication snapshot. Hosted live/media/live-model execution remains local-only; article OCR is **NOT VERIFIED**.

## Core functional requirements

| Requirement | Scenario(s) / layer | Tests / probe / gate | Evidence |
|---|---|---|---|
| FR-01 Catalog integrity (24/22/60/2, provenance, rejection) | S11, dashboard catalog | `tests/test_catalog.py`, `tests/test_ui.py`; probe catalog checks | `docs/evidence.md` |
| FR-02 Request validation and clarification | S5 | `tests/test_planner.py`, `tests/test_routing.py`, `tests/test_app.py`, `tests/test_cli.py` | `docs/evidence.md` |
| FR-03 Deterministic routing across 22 playbooks | S1-S4, S9; dashboard plan | `tests/test_routing.py`; probe 22-route checks; UJ-E2E-02 | `docs/evidence.md` |
| FR-04 Plan composition and evidence contract | S1, S2, S4, S6 | `tests/test_planner.py`; UJ-E2E-02 | `docs/evidence.md` |
| FR-05 Evidence-based completion gate | S6-S8; dashboard verify | `tests/test_verifier.py`, `tests/test_runner.py`; UJ-E2E-03 | `docs/evidence.md` |
| FR-06 Human gate enforcement | S4, S9, S10; live workflow | `tests/test_verifier.py`; live workflow BLOCK check | `docs/evidence.md` |
| FR-07 Read-only / no side effects | S4, S5 | planner/verifier tests; dashboard subprocess model | `docs/evidence.md` |
| FR-08 Local deterministic execution and run export | S11, all exports | `tests/test_runner.py`, `tests/test_compare.py`; gate/regression | `docs/evidence.md` |

## Level B and optional layer traceability

| Layer / requirement | Implementation | Verification | Evidence |
|---|---|---|---|
| NFR-10 Real UI + E2E + Allure | `ui/`, `tests/e2e/`, Playwright/Allure scripts | UJ-E2E-01..04; 4 passed; reports verified; Trace Viewer opened | `docs/user-journey-e2e-plan.md`, `docs/evidence.md` |
| NFR-11 Video/GIF | `scripts/journey_video.py`, recorder, verifier | 16/16 checks; `--post-only` rebuild passed; GIF 3.8 MB | `docs/video-evidence.md` |
| NFR-12 Local live model | `src/pstack_poc/live.py`, probe/workflow, `evals/test_live.py` | probe 7/7; workflow pass; 2 live tests pass; gates preserved | `docs/live-model-probe.md` |
| NFR-13 Promptfoo local eval | `evals/promptfoo/`, `scripts/run_promptfoo_eval.mjs` | 5/5 passed, 0 failed/errors; local provider only | `docs/promptfoo-eval.md` |
| NFR-14 MCP | `src/pstack_poc/mcp_server.py`, probe + tests | 10/10 probe; 5 unit tests | `docs/local-agent-and-mcp.md` |
| NFR-15 Code intelligence | CodeGraph + GitNexus | CodeGraph 60/674/1561; GitNexus 133/1136/1834; wiki status in final snapshot | `docs/local-agent-and-mcp.md`, `docs/system-architecture.md` |
| NFR-16 Markdown quality | `scripts/validate_markdown.py` | 63 files passed | `docs/evidence.md` |
| NFR-17 Evidence retention | `results/sample/`, `assets/user-journey.gif` | small evidence + GIF retained; generated outputs ignored | `docs/evidence.md` |
| Regression contract | baseline/faulted/reverted | faulted exit 1 (11 regressions), reverted exit 0 | `docs/gate-report.md` |
| Hosted CI | `.github/workflows/ci.yml` offline + e2e-allure | `run 52971062758 on code-bearing `cc89e12`: success (offline + e2e-allure)` | `docs/evidence.md` |

## User journeys

| Journey | Acceptance criteria | Status |
|---|---|---|
| UJ-001 Route a goal and produce a verification contract | `docs/acceptance-criteria/UJ-001-route-and-plan.md` | VERIFIED |
| UJ-002 Block unverified or unapproved completion | `docs/acceptance-criteria/UJ-002-verify-and-block.md` | VERIFIED |
| UJ-003 Dashboard E2E and Allure | `docs/acceptance-criteria/UJ-003-dashboard-e2e-allure.md` | VERIFIED |
| UJ-004 Video and GIF | `docs/acceptance-criteria/UJ-004-video-gif.md` | VERIFIED |
| UJ-005 Live model, Promptfoo, MCP | `docs/acceptance-criteria/UJ-005-live-promptfoo-mcp.md` | VERIFIED |
