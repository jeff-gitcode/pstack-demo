# Verification Matrix

| Layer | Applicable? | Implementation | Observed verification | Status |
|---|---|---|---|---|
| Offline unit tests | Yes | `tests/` | Part of `152 passed` | VERIFIED |
| Deterministic scenarios/e2e | Yes | `evals/test_e2e.py`, `evals/scenarios.py` | 11 scenarios + 3 negative controls pass | VERIFIED |
| Smoke | Yes | `evals/test_smoke.py` | 3 smoke tests pass | VERIFIED |
| Target probe | Yes | `scripts/probe_target.py` | `32/32 checks passed`; exit `0` | VERIFIED |
| One-command gate | Yes | `scripts/run_evals.sh` | exit `0`; exact final marker; 11/11 | VERIFIED |
| Regression compare | Yes | `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py` | faulted exit `1` (11 regressions); reverted exit `0` | VERIFIED |
| Markdown validation | Yes | `scripts/validate_markdown.py`, gate step | `37 files passed`; exit `0` | VERIFIED |
| Config enforcement | Yes | `config.py`, `tests/test_config.py`, `tests/test_cli.py` | defaults, overrides, unsupported mode, missing catalog tested | VERIFIED |
| Data boundary/catalog tamper | Yes | `catalog.py`, `tests/test_catalog.py` | count/reference/duplicate/provenance/malformed file tests pass | VERIFIED |
| Fault negative controls | Yes | `faults.py`, `tests/test_runner.py`, `evals/test_e2e.py` | all three faults caught by intended scenarios/checks | VERIFIED |
| Evaluator/judge calibration | No | No model-based checks | Not applicable to deterministic target | NOT APPLICABLE |
| Trajectory/component/conversational | No | No real model traces/tools/multi-turn context | Not applicable | NOT APPLICABLE |
| UI/browser E2E/Allure | No | Level A gate only | Omitted per build contract | NOT APPLICABLE |
| Video/GIF | No | Level A gate only | Omitted per build contract | NOT APPLICABLE |
| Live model layer | No | Local deterministic only | Omitted per build contract | NOT APPLICABLE |
| Hosted CI | Skeleton only | `.github/workflows/ci.yml` | No hosted run observed | NOT VERIFIED |
| Remote push | None | No remote configured | No push performed | NOT VERIFIED |
| Article six-card OCR | Not executed | No OCR tooling installed | Card text not extracted | NOT VERIFIED |
| Evidence authenticity | Out of scope | Structured attestation only | Commands/artifacts are not re-run/opened | DESIGN LIMIT |

## Fixture and secret check

- Data fixtures are synthetic JSON files under `data/`; no tokens, credentials, private URLs, or real personal data are stored.
- Local absolute paths are described in docs only where needed for method; no sensitive values exist in repository files.
- Downloaded article HTML and the upstream clone lived under `/tmp` and are not committed.

## Summary

All in-scope Level A layers are **VERIFIED** locally. Hosted CI, remote publication, and article card OCR are **NOT VERIFIED**. UI/E2E/video/live-model layers are **NOT APPLICABLE** to the selected scope.
