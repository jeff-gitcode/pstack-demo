# User-Journey, Acceptance-Criteria, and E2E Plan

- **Surface:** local dashboard at `http://127.0.0.1:8765` (`ui/app.py` + `ui/index.html`) and its JSON endpoints `/health`, `/api/catalog`, `/api/probe`, `/api/plan`, `/api/verify`, `/api/regression`, `/api/examples/<name>`.
- **Core property:** every dashboard action invokes a real local CLI/script subprocess. There are no mocked responses or hardcoded result payloads.
- **Runner:** Playwright `1.66.1` with `playwright.e2e.config.ts`; dedicated port (`PSTACK_UI_PORT`, default `8765`), `/health` readiness check, fresh browser context per test, trace `on`, screenshot `on`, Allure results in `JOURNEY_ALLURE_DIR` (default `results/allure-results`).

## Journeys

| ID | Journey | Browser test | Primary assertions | Evidence |
|---|---|---|---|---|
| UJ-E2E-01 | Catalog and probe readiness | `tests/e2e/dashboard.spec.ts` test 1 | Health `ok`; catalog counts 24/22/60/2; probe `32/32 checks passed` | `results/e2e-screenshots/uj-e2e-01-*.png`; trace |
| UJ-E2E-02 | Plan a feature task | test 2 | Decision `PLAN`; Feature playbook; evidence contract includes entered criteria | `uj-e2e-02-plan.png`; trace |
| UJ-E2E-03 | Verify PASS and BLOCK | test 3 | Verified example → `PASS`; unverified example → `BLOCK` with `missing_evidence` | `uj-e2e-03-verify-pass.png`, `uj-e2e-03-verify-block.png`; trace |
| UJ-E2E-04 | Regression comparison | test 4 | Faulted regression `YES`; reverted clean `YES`; 11 regressions text visible | `uj-e2e-04-regression.png`; trace |

## Commands

```bash
JOURNEY_ALLURE_DIR=results/allure-results npm run e2e
npm run allure
npm run verify:allure
```

- `npm run e2e` cleans previous generated E2E/Allure outputs, starts the real dashboard via Playwright `webServer`, runs the four journeys, and writes Allure results.
- `npm run allure` generates the directory report `results/allure-report/` and standalone `results/allure-single.html`.
- `npm run verify:allure` opens the single-file report via `file://`, the directory report via loopback HTTP, and a real Playwright trace archive in the Trace Viewer; it writes screenshots and `results/allure-verification/summary.json`.

## Observed result

- E2E: `4 passed (11.2s)`; 6 explicit journey screenshots + 4 Playwright traces; 10 screenshot attachments in Allure results.
- Allure directory report: generated; standalone single file `2,632,425 bytes`.
- Browser verification: single-file `VERIFIED`, HTTP report `VERIFIED`, Trace Viewer `VERIFIED`; results `4 passed`, traces `4` with `trace.trace` confirmed; verification screenshots saved.

## Journey-to-acceptance mapping

- `docs/user-journeys/UJ-003-dashboard-e2e-allure.md`
- `docs/acceptance-criteria/UJ-003-dashboard-e2e-allure.md`
