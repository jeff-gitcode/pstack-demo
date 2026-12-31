# UJ-003 — Dashboard Journeys, Playwright E2E, and Allure Reports

- **Actor:** developer or reviewer validating the pstack workflow gate in a browser.
- **Goal:** drive the real dashboard through catalog/probe, plan, verify, and regression journeys, then inspect browser evidence in Allure.
- **Preconditions:** `uv sync --frozen`, `npm ci`, Chromium available (local cache or `npx playwright install chromium`), Java 21 for Allure CLI.
- **Requirements:** FR-01–FR-08 at the UI layer; Level B evidence contract.

## Flow

| Step | Exact command / action | Expected result | Observed |
|---|---|---|---|
| 1 | `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e` | 4 browser journeys pass against real subprocesses | `4 passed (13.9s)` |
| 2 | `npm run allure` | Allure directory + single-file report generated | `results/allure-report/`; `results/allure-single.html` 2,632,425 bytes |
| 3 | `npm run verify:allure` | Reports open via `file://` and HTTP; trace archive opens in Trace Viewer | Single-file VERIFIED; HTTP VERIFIED; Trace Viewer VERIFIED; 4 traces confirmed |

## Dashboard endpoints

| Control | Real path | Evidence |
|---|---|---|
| Run catalog | subprocess `python -m pstack_poc catalog` | counts 24/22/60/2 rendered from JSON |
| Run target probe | subprocess `python scripts/probe_target.py` | `target probe: 32/32 checks passed` |
| Build plan | temp request + `python -m pstack_poc plan --request …` | `PLAN` + playbook/evidence JSON |
| Verify completion | temp request + `python -m pstack_poc verify --request …` | `PASS` or `BLOCK` with exit code |
| Run regression comparison | `prepare_regression_demo.py` + two `compare_runs.py` calls | faulted exit 1, reverted exit 0 |

**Evidence:** `results/e2e-screenshots/`, `results/allure-results/`, `results/allure-report/`, `results/allure-single.html`, `results/allure-verification/` (generated); `docs/evidence.md`.
