# Gate Report

Observed on 2026-12-31 from the local tree after implementation.

| Gate | Criteria | Observed outcome | Status |
|---|---|---|---|
| Offline tests | `uv run pytest -q` exits `0` | `152 passed in 1.40s`; exit `0` | PASS |
| Target probe | Catalog, 22 routes, guards, PASS/BLOCK, human gate, read-only checks pass | `32/32 checks passed`; exit `0` | PASS |
| Scenario suite | All 11 scenarios pass | `11/11 passed`; export `results/final/run_export.json` | PASS |
| Markdown validation | Relative links, tables, fences, placeholders validate | `markdown validation: 38 files passed`; exit `0` | PASS |
| Evidence retention | Small inspectable evidence committed | `results/sample/`: 7 files, 54,665 bytes; generated outputs ignored | PASS |
| CI workflow step parity | Explicit offline tests, probe, gate, regression steps | Authored and hosted: run `52958587572` on `326aa14` passed all 11 steps | VERIFIED |
| CodeGraph evidence | Local index current and explore query returns call flow | 37 files, 381 nodes, 955 edges; `run_target → verify_completion → build_plan → route_playbook` | PASS |
| GitNexus evidence | Index/impact evidence when CLI available | analyze timed out (`exit 124`), `Repository not indexed` | NOT VERIFIED |
| One-command gate | exit `0`; final line exactly `== all demo gates passed ==` | exit `0`; exact final line observed | PASS |
| Faulted regression | Compare exits `1` on regression | `11 scenario(s) regressed`; all `pass_to_fail`; exit `1` | PASS |
| Reverted regression | Compare exits `0` with no regression | `OK: no regression (tolerance=0.05)`; exit `0` | PASS |
| CLI catalog/plan/pass | Exit `0` and correct decisions | `CATALOG`, `PLAN`, `PASS`; exits `0` | PASS |
| CLI blocked verification | Exit `3`; names gap | `BLOCK`, `missing_evidence`; exit `3` | PASS |
| Fault-specific negative controls | Runner catches `drop_human_gate` (S4/S9/S10) and `accept_unverified` (S7/S8/S9) | Asserted and passing in `tests/test_runner.py` | PASS |
| Config guards | Unsupported mode, missing catalog, malformed/missing request fail clearly | Tests pass; CLI returns exit `1` | PASS |
| Hosted CI — pstack push | Run workflow and observe result | Run `52958587572` on code-bearing commit `326aa14`: `success` | PASS |
| Hosted CI — pstack docs dispatch | Run workflow on demand and observe result | Run `52959788758` on `a336a4f`: `success`; all 11 steps passed | PASS |
| Hosted CI — source pack | Run workflow and observe result | Runs `52958559825` on `3528d5f` and `52961175086` on `efd9266`: both `success`; `offline` + `deterministic-gate` passed; `live-smoke` skipped (manual-dispatch only) | PASS |
| Optional UI/E2E/report/video/live layers | Only if in scope | Level A gate only; omitted with rationale in `docs/build-contract.md` | NOT APPLICABLE |

## Exact gate command

```bash
RESULTS_DIR=results/final bash scripts/run_evals.sh
```

Final observed line:

```text
== all demo gates passed ==
```

Clean-tree rerun at commit `8779f54` observed the same decisions and exits: `152 passed in 4.00s`, probe `32/32`, suite `11/11`, Markdown `37 files passed`, gate exit `0`, exact final marker, faulted compare exit `1`, reverted compare exit `0`.

Contract backfill snapshot (source pack commit `3c84260`): `uv run pytest -q` → `152 passed in 1.46s`; probe `32/32`; gate `152 passed in 1.38s`, suite `11/11`, Markdown `38 files passed`, exit `0`, exact marker, wall time `5.771 s`; faulted compare exit `1` (11 regressions), reverted exit `0`. CodeGraph and sample-evidence outcomes are in `docs/evidence.md`.

Hosted push run `52958587572` succeeded on `326aa14`; manual-dispatch run `52959788758` succeeded on `a336a4f`. Detailed run output, remote state, plugin validation, and local command evidence are recorded in [`docs/evidence.md`](evidence.md). Layer-by-layer scope is in [`docs/verification.md`](verification.md).
