# Acceptance Criteria — UJ-003 Dashboard, E2E, and Allure

- [x] Dashboard binds to `127.0.0.1` only and exposes `/health`.
- [x] Every control invokes a real CLI/script subprocess and renders its actual output.
- [x] `/api/catalog` returns 24/22/60/2; `/api/probe` returns `32/32 checks passed`.
- [x] `/api/plan` routes the feature request to the Feature playbook.
- [x] `/api/verify` returns `PASS` for complete evidence and `BLOCK` (exit 3) for missing evidence.
- [x] `/api/regression` reports faulted regression `true` and reverted clean `true`.
- [x] Four Playwright journeys pass with fresh browser contexts and real subprocess calls.
- [x] Six journey screenshots and four trace archives are generated; Allure results count 4 passed.
- [x] Allure directory report and standalone single-file report are generated.
- [x] Both reports load in Chromium (`file://` and HTTP); trace archive opens in Playwright Trace Viewer; verification screenshots saved.
- [x] Default Python offline gate remains unchanged and does not run browser tests.
