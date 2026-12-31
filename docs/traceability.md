# Requirements Traceability

This is the Step 0 skeleton, updated during verification with final observed results.

| Requirement | Scenario(s) | Planned test / probe / gate | Evidence |
|---|---|---|---|
| FR-01 Catalog integrity (24/22/60/2, provenance, rejection) | S11 | `tests/test_catalog.py`; `scripts/probe_target.py` catalog checks; `evals/test_e2e.py[S11]` | `docs/evidence.md` |
| FR-02 Request validation and clarification | S5 | `tests/test_planner.py`; `evals/test_e2e.py[S5]`; probe guard checks | `docs/evidence.md` |
| FR-03 Deterministic routing across 22 playbooks | S1, S2, S3, S4, S9 | `tests/test_routing.py` (all 22 routes); `scripts/probe_target.py` 22-route check; scenario suite | `docs/evidence.md` |
| FR-04 Plan composition and evidence contract | S1, S2, S4 | `tests/test_planner.py`; `evals/test_e2e.py`; `scripts/probe_target.py` | `docs/evidence.md` |
| FR-05 Evidence-based completion gate | S6, S7, S8 | `tests/test_verifier.py`; negative-control tests; scenario suite | `docs/evidence.md`, `docs/gate-report.md` |
| FR-06 Human gate enforcement | S9, S10 | `tests/test_verifier.py`; negative-control tests; scenario suite | `docs/evidence.md`, `docs/gate-report.md` |
| FR-07 Read-only / no side effects | S4 | `tests/test_planner.py::test_plan_has_no_side_effects`; `tests/test_cli.py` | `docs/evidence.md` |
| FR-08 Local deterministic execution and run export | S11, all exports | `tests/test_config.py`; `tests/test_runner.py`; gate suite export; regression compare | `docs/evidence.md`, `docs/gate-report.md` |

## Non-functional / harness traceability

| Item | Verification | Evidence |
|---|---|---|
| NFR-01 Python + uv lock | `uv sync --frozen`; `uv run python --version` | `docs/evidence.md` |
| NFR-02 Offline deterministic gate | `uv run pytest -q`; `scripts/run_evals.sh` | `docs/evidence.md`, `docs/gate-report.md` |
| NFR-03 Synthetic data only | fixture review + secret/PII grep | `docs/evidence.md` |
| NFR-04 Config truth | `tests/test_config.py`, CLI unsupported-mode tests | `docs/evidence.md` |
| NFR-05 Honest evidence | final tree rerun; `NOT VERIFIED` marks for hosted CI and unrun layers | `docs/verification.md` |
| Regression contract | baseline/faulted/reverted exports + compare exits `1`/`0` | `docs/gate-report.md` |
| CI offline + probe skeleton | workflow file; hosted execution `NOT VERIFIED` | `docs/verification.md` |

## User journeys

| Journey | Acceptance criteria | Test matrix |
|---|---|---|
| UJ-001 Route a goal and produce a verification contract | `docs/acceptance-criteria/UJ-001-route-and-plan.md` | `docs/test-matrix/traceability.md` |
| UJ-002 Block unverified or unapproved completion | `docs/acceptance-criteria/UJ-002-verify-and-block.md` | `docs/test-matrix/traceability.md` |
