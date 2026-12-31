# Verification Matrix

| Layer | Applicable? | Implementation | Observed verification | Status |
|---|---|---|---|---|
| Offline unit tests | Yes | `tests/` | Part of `152 passed` | VERIFIED |
| Deterministic scenarios/e2e | Yes | `evals/test_e2e.py`, `evals/scenarios.py` | 11 scenarios + 3 negative controls pass | VERIFIED |
| Smoke | Yes | `evals/test_smoke.py` | 3 smoke tests pass | VERIFIED |
| Target probe | Yes | `scripts/probe_target.py` | `32/32 checks passed`; exit `0` | VERIFIED |
| One-command gate | Yes | `scripts/run_evals.sh` | exit `0`; exact final marker; 11/11 | VERIFIED |
| Regression compare | Yes | `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py` | faulted exit `1` (11 regressions); reverted exit `0` | VERIFIED |
| Markdown validation | Yes | `scripts/validate_markdown.py`, gate step | `38 files passed`; exit `0` | VERIFIED |
| Evidence retention | Yes | `results/sample/`, `.gitignore` | 7 committed files, 54,665 bytes; generated outputs ignored | VERIFIED |
| CI workflow step parity | Authored | `.github/workflows/ci.yml` | Explicit tests, probe, catalog, gate, regression exports, faulted/reverted compares | AUTHORED |
| Code intelligence — CodeGraph | Yes | `codegraph 1.6.4` CLI | `37 files`, `381 nodes`, `955 edges`; call flow and blast radius observed | VERIFIED |
| Code intelligence — GitNexus | Attempted | `gitnexus 1.6.12` CLI | `analyze` timed out at 120s and bounded 140s retry (`exit 124`); `Repository not indexed` | NOT VERIFIED |
| Config enforcement | Yes | `config.py`, `tests/test_config.py`, `tests/test_cli.py` | defaults, overrides, unsupported mode, missing catalog tested | VERIFIED |
| Data boundary/catalog tamper | Yes | `catalog.py`, `tests/test_catalog.py` | count/reference/duplicate/provenance/malformed file tests pass | VERIFIED |
| Fault negative controls | Yes | `faults.py`, `tests/test_runner.py`, `evals/test_e2e.py` | all three faults caught by intended scenarios/checks | VERIFIED |
| Evaluator/judge calibration | No | No model-based checks | Not applicable to deterministic target | NOT APPLICABLE |
| Trajectory/component/conversational | No | No real model traces/tools/multi-turn context | Not applicable | NOT APPLICABLE |
| UI/browser E2E/Allure | No | Level A gate only | Omitted per build contract | NOT APPLICABLE |
| Video/GIF | No | Level A gate only | Omitted per build contract | NOT APPLICABLE |
| Live model layer | No | Local deterministic only | Omitted per build contract | NOT APPLICABLE |
| Hosted CI | Yes | `.github/workflows/ci.yml` | Push run `52958587572` on `326aa14` and manual-dispatch run `52959788758` on `a336a4f`: both `success`; all 11 steps passed each | VERIFIED |
| Remote push | Yes | `origin https://github.com/jeff-gitcode/pstack-demo.git` | `main` pushed at `326aa14`; docs-only commits push separately and are excluded by CI path filters | VERIFIED |
| Source pack hosted CI | Yes | `.github/workflows/ci.yml` in `codeflow-demo` | Runs `52958559825` on `3528d5f` and `52961175086` on `efd9266`: both `success`; `offline` + `deterministic-gate` passed; `live-smoke` skipped | VERIFIED |
| Plugin validation | Yes | `claude plugin validate` | Marketplace and plugin manifests both `Validation passed` | VERIFIED |
| Installed skill sync | Yes | symlink + `diff -qr` + manifest | Canonical 53-file pack, 6 prompts, digest `f716dd202cd8`; diff empty | VERIFIED |
| Article six-card OCR | Not executed | No OCR tooling installed | Card text not extracted | NOT VERIFIED |
| Evidence authenticity | Out of scope | Structured attestation only | Commands/artifacts are not re-run/opened | DESIGN LIMIT |

## Fixture and secret check

- Data fixtures are synthetic JSON files under `data/`; no tokens, credentials, private URLs, or real personal data are stored.
- Local absolute paths are described in docs only where needed for method; no sensitive values exist in repository files.
- Downloaded article HTML and the upstream clone lived under `/tmp` and are not committed.
- Committed sample evidence contains only synthetic outputs and tool status text; no secrets or real PII.
- Generated code-intelligence trees (`.codegraph-wsl/`, `.gitnexus/`) are ignored; tool-vendored skill docs are excluded from authored-Markdown validation.

## Summary

All in-scope Level A layers are **VERIFIED**, including committed sample evidence, CodeGraph CLI evidence, remote publication, and hosted CI runs `52958587572` and `52959788758`. GitNexus analysis, CodeGraph MCP, and article card OCR are **NOT VERIFIED**. UI/E2E/video/live-model layers are **NOT APPLICABLE** to the selected scope.
