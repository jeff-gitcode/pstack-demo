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
