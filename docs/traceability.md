# Requirements Traceability

Final verification status: all in-scope requirements are **VERIFIED**, including remote publication and hosted CI runs `52958587572` (push) and `52959788758` (manual dispatch); GitNexus analysis, CodeGraph MCP, and article card OCR are **NOT VERIFIED**; UI/E2E/video/live-model layers are **NOT APPLICABLE**.

| Requirement | Scenario(s) | Tests / probe / gate | Observed evidence |
|---|---|---|---|
| FR-01 Catalog integrity (24/22/60/2, provenance, rejection) | S11 | `tests/test_catalog.py` (19 tests); probe catalog checks; `tests/test_cli.py` config/catalog guards | `docs/evidence.md` — `CATALOG`, `32/32`, `152 passed` |
| FR-02 Request validation and clarification | S5 | `tests/test_planner.py`, `tests/test_routing.py`, `tests/test_app.py`, `tests/test_cli.py`; probe missing-criteria/unknown-override checks | `docs/evidence.md` |
| FR-03 Deterministic routing across 22 playbooks | S1, S2, S3, S4, S9 | `tests/test_routing.py` (22 routes + override/no-match/tie); probe 22-route checks | `docs/evidence.md` — probe `32/32` |
| FR-04 Plan composition and evidence contract | S1, S2, S4, S6 | `tests/test_planner.py`, `tests/test_app.py`, `tests/test_cli.py`; probe override/plan checks | `docs/evidence.md` — plan CLI/JSON observed |
| FR-05 Evidence-based completion gate | S6, S7, S8 | `tests/test_verifier.py`, `tests/test_runner.py`; probe verified/unverified checks | `docs/evidence.md`, `docs/gate-report.md` |
| FR-06 Human gate enforcement | S4, S9, S10 | `tests/test_planner.py`, `tests/test_verifier.py`, `tests/test_app.py`; probe human-gate check | `docs/evidence.md`, `docs/gate-report.md` |
| FR-07 Read-only / no side effects | S4, S5 | `tests/test_planner.py`, scenario checks, probe read-only check | `docs/evidence.md` |
| FR-08 Local deterministic execution and run export | S11, all exports | `tests/test_config.py`, `tests/test_runner.py`, `tests/test_compare.py`; gate export; regression compare | `docs/evidence.md` — gate `11/11`; faulted `1`, reverted `0` |

## Non-functional and harness traceability

| Item | Verification | Observed evidence |
|---|---|---|
| NFR-01 Python + uv lock | `uv sync --frozen`; lockfile present | `docs/evidence.md` |
| NFR-02 Offline deterministic gate | `uv run pytest -q`; `scripts/run_evals.sh` | `152 passed`; gate exit `0`, exact marker |
| NFR-03 Synthetic data only | Fixture review; secret scan | `docs/verification.md` |
| NFR-04 Config truth | `tests/test_config.py`, `tests/test_cli.py`, `tests/test_app.py` | `docs/evidence.md` |
| NFR-05 Honest evidence | Final rerun; `NOT VERIFIED` labels for GitNexus/CodeGraph MCP/OCR | `docs/verification.md`, `docs/evidence.md` |
| NFR-06 Documentation quality | `scripts/validate_markdown.py`, gate step | `38 files passed`; exit `0` |
| NFR-07 Evidence retention | `git ls-files results/sample`, `.gitignore`, `docs/evidence.md` | 7 files, 54,665 bytes committed; generated outputs ignored |
| NFR-08 CI step parity | `.github/workflows/ci.yml`; hosted runs `52958587572`, `52959788758` | Explicit tests, probe, catalog, gate, regression exports, faulted/reverted compares all passed on `326aa14` and `a336a4f`; **VERIFIED** |
| NFR-09 Code intelligence | `codegraph init/status/sync/explore`; `gitnexus analyze` bounded attempts | CodeGraph 37/381/955 verified; GitNexus analyze timed out, no index (**NOT VERIFIED**) |
| Regression contract | baseline/faulted/reverted exports; compare exits `1`/`0` | `docs/gate-report.md` |
| CI offline + probe + gate + regression workflow | `.github/workflows/ci.yml`; hosted runs `52958587572` on `326aa14`, `52959788758` on `a336a4f` | `docs/verification.md` — **VERIFIED** |

## User journeys

| Journey | Acceptance criteria | Test matrix | Status |
|---|---|---|---|
| UJ-001 Route a goal and produce a verification contract | `docs/acceptance-criteria/UJ-001-route-and-plan.md` | `docs/test-matrix/traceability.md` | VERIFIED |
| UJ-002 Block unverified or unapproved completion | `docs/acceptance-criteria/UJ-002-verify-and-block.md` | `docs/test-matrix/traceability.md` | VERIFIED |
