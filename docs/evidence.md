# Evidence — Observed Local Results

All results below were observed on 2026-12-31 in `/mnt/d/dev/pstack-demo` on WSL2 Linux with Python 3.14.4, uv 0.11.7, pytest 9.2.0, CodeGraph 1.6.4, and GitNexus 1.6.12. The early tables record implementation and clean-tree snapshots; **Contract backfill snapshot** records the later prompt/CI/evidence/code-intelligence pass; **Hosted CI and publication** records the verified remote runs. Generated `results/final/` and `results/regression-demo/` outputs are local-only; 7 small files under `results/sample/` are committed. Counts and exits matched across reruns; durations vary by run.

## Environment and dependency setup

| Check | Command | Observed result | Exit |
|---|---|---|---|
| Python | `python3 --version` | `Python 3.14.4` | `0` |
| uv | `uv --version` | `uv 0.11.7 (x86_64-unknown-linux-gnu)` | `0` |
| Lock/sync (initial) | `uv lock && uv sync --frozen` | `Resolved 7 packages`; built `pstack-poc`; installed 6 packages (including `pstack-poc`, `pytest 9.2.0`) | `0` |
| Final frozen sync | `uv sync --frozen` | `Checked 6 packages in 44ms` | `0` |

## Offline tests

| Check | Command | Observed result | Exit |
|---|---|---|---|
| Offline tests (final standalone run) | `uv run pytest -q` | `152 passed in 1.16s` | `0` |
| Offline tests (inside final gate run) | `uv run pytest -q` via `scripts/run_evals.sh` | `152 passed in 1.40s` | `0` |

The 152 tests include config, catalog integrity/tampering, all 22 routes, planner composition, verifier pass/block matrix, app dispatch, CLI/exit codes, compare semantics, runner/faults/exports, scenario contract, 11 scenario e2e tests, 3 smoke tests, and 3 negative-control tests.

## Probe, gate, and CLI demos

| Check | Command | Observed result | Exit |
|---|---|---|---|
| Target probe | `uv run python scripts/probe_target.py` | `target probe: 32/32 checks passed` | `0` |
| Markdown validation | `uv run python scripts/validate_markdown.py` | `markdown validation: 37 files passed` | `0` |
| One-command gate | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | `152 passed in 1.40s`; probe `32/32`; suite `11/11`; Markdown `37 files passed`; final line `== all demo gates passed ==`; duration `5.285 s` | `0` |
| Catalog CLI | `uv run python -m pstack_poc catalog` | `CATALOG: 24 principles, 22 playbooks, 60 skills, 2 subagents; valid.` | `0` |
| Plan CLI | `uv run python -m pstack_poc plan --request data/examples/feature_plan.json` | `PLAN: use the Feature playbook with 5 principles, 5 skills, and 2 evidence requirements.` | `0` |
| Verify pass CLI | `uv run python -m pstack_poc verify --request data/examples/verified_completion.json` | `PASS: 2 done criteria verified; no human gate required.` | `0` |
| Verify block CLI | `uv run python -m pstack_poc verify --request data/examples/unverified_completion.json` | `BLOCK: 1 gap(s): example plan command exits zero: missing_evidence` | `3` |

## Regression comparison

| Check | Command | Observed result | Exit |
|---|---|---|---|
| Prepare exports | `uv run python scripts/prepare_regression_demo.py` | `baseline: 11/11 passed (fault=None)`; `faulted: 0/11 passed (fault=wrong_outcome)`; `reverted: 11/11 passed (fault=None)` | `0` |
| Compare faulted | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json` | `REGRESSION: 11 scenario(s) regressed (tolerance=0.05)`; all 11 are `pass_to_fail` | `1` |
| Compare reverted | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json` | `OK: no regression (tolerance=0.05)` | `0` |

## Generated artifacts (local, gitignored)

| Artifact | Size observed | Purpose |
|---|---|---|
| `results/final/run_export.json` | 43,285 bytes | Gate scenario export (11/11 passed) |
| `results/final/catalog.json` | 1,385 bytes | CLI catalog output |
| `results/final/feature-plan.json` | 5,126 bytes | CLI plan output |
| `results/final/verify-pass.json` | 2,080 bytes | CLI PASS output |
| `results/final/verify-block.json` | 2,259 bytes | CLI BLOCK output |
| `results/regression-demo/baseline.json` | 43,285 bytes | Baseline run |
| `results/regression-demo/faulted.json` | 15,518 bytes | Faulted run (`wrong_outcome`) |
| `results/regression-demo/reverted.json` | 43,285 bytes | Reverted run |

## Committed sample evidence (`results/sample/`)

| Artifact | Size | Purpose |
|---|---|---|
| `results/sample/catalog.json` | 1,385 bytes | Observed CLI catalog result |
| `results/sample/feature-plan.json` | 5,126 bytes | Observed feature plan result |
| `results/sample/verify-pass.json` | 2,080 bytes | Observed PASS result |
| `results/sample/verify-block.json` | 2,259 bytes | Observed BLOCK result |
| `results/sample/run_export.json` | 43,285 bytes | Observed 11/11 gate suite export |
| `results/sample/codegraph-status.txt` | 456 bytes | CodeGraph index status (37 files, 381 nodes, 955 edges) |
| `results/sample/gitnexus-status.txt` | 74 bytes | GitNexus `Repository not indexed` status |
| **Total** | **54,665 bytes** | 7 committed files; generated `results/final/` and `results/regression-demo/` stay ignored |

## Source and access evidence

| Item | Observed evidence |
|---|---|
| Article access | Default `curl` returned WeChat environment-verification page; mobile WeChat UA returned HTTP 200 with title `24 条原则、22 套流程 pstack 入门指南`, author `薛定谔爱编程`, summary metadata, and six-card list. |
| Article card text | Six cards are images; `tesseract` and Python OCR packages were not installed, so card OCR was not executed. **NOT VERIFIED.** |
| Upstream catalog | clone at `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`; `find`/`wc` observed 24 `principle-*` dirs, 22 playbook files, 60 skill dirs, 2 agent files. |
| Generator pack sync | `uv run python scripts/sync_plugin_template.py --check` in `codeflow-demo` at commit `3c84260`: `45 template files + 6 prompts; digest f716dd202cd8`; installed skill symlink diff empty, 53 files, 6 prompts. |
| Catalog derivation | `data/pstack_catalog.json` contains 24 principles, 22 playbooks, 60 skills, 2 subagents and cites article + upstream commit. |

## Clean-tree rerun at commit 8779f54

Executed after committing the documentation and Markdown validator, with `git status --short` empty before and after:

| Check | Command | Observed result | Exit |
|---|---|---|---|
| Frozen sync | `uv sync --frozen` | `Checked 6 packages in 53ms` | `0` |
| Offline tests | `uv run pytest -q` | `152 passed in 2.72s` | `0` |
| Target probe | `uv run python scripts/probe_target.py` | `target probe: 32/32 checks passed` | `0` |
| One-command gate | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | `152 passed in 4.00s`; probe `32/32`; suite `11/11`; Markdown `37 files passed`; final line `== all demo gates passed ==`; wall time `17.274 s` | `0` |
| CLI catalog/plan/pass | `python -m pstack_poc catalog` / `plan` / `verify verified_completion.json` | Decisions `CATALOG`, `PLAN`, `PASS` | `0` each |
| CLI blocked verify | `python -m pstack_poc verify --request data/examples/unverified_completion.json` | `BLOCK` | `3` |
| Regression exports | `uv run python scripts/prepare_regression_demo.py` | baseline `11/11`, faulted `0/11`, reverted `11/11` | `0` |
| Faulted compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json` | `REGRESSION: 11 scenario(s) regressed (tolerance=0.05)` | `1` |
| Reverted compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json` | `OK: no regression (tolerance=0.05)` | `0` |
| Repository cleanliness | `git status --short`; `git rev-parse --short HEAD`; `git remote` | 0 status lines; HEAD `8779f54`; 0 remotes | n/a |

## Contract backfill snapshot (source pack commit 3c84260)

| Check | Command | Observed result | Exit |
|---|---|---|---|
| Standalone tests | `uv run pytest -q` | `152 passed in 1.46s` | `0` |
| Target probe | `uv run python scripts/probe_target.py` | `target probe: 32/32 checks passed` | `0` |
| One-command gate | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | `152 passed in 1.38s`; probe `32/32`; suite `11/11`; Markdown `38 files passed`; final line `== all demo gates passed ==`; wall time `5.771 s` | `0` |
| CLI catalog/plan/pass | `python -m pstack_poc catalog` / `plan` / `verify verified_completion.json` | Decisions `CATALOG`, `PLAN`, `PASS` | `0` each |
| CLI blocked verify | `python -m pstack_poc verify --request data/examples/unverified_completion.json` | `BLOCK` | `3` |
| Regression exports | `uv run python scripts/prepare_regression_demo.py` | baseline `11/11`, faulted `0/11`, reverted `11/11` | `0` |
| Faulted compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json` | `REGRESSION: 11 scenario(s) regressed (tolerance=0.05)` | `1` |
| Reverted compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json` | `OK: no regression (tolerance=0.05)` | `0` |
| CodeGraph init/status | `codegraph init --local-only -y .`; `codegraph sync .`; `codegraph status .` | Initial 37 files / 379 nodes / 951 edges; after sync 37 files / 381 nodes / 955 edges; `Index is up to date` | `0` |
| CodeGraph explore | `codegraph explore "run_target build_plan verify_completion route_playbook" -p .` | Flow `run_target → verify_completion → build_plan → route_playbook`; 17 symbols across 4 files; caller/test blast radius returned | `0` |
| GitNexus analyze | `gitnexus analyze .`; bounded retry `--index-only --skip-skills --no-stats --workers 2 --verbose` | No index; first attempt exceeded 120s; bounded attempt exited `124` at 140s | timeout |
| GitNexus status | `gitnexus status` | `Repository not indexed` | `0` |

## Hosted CI and publication (2026-12-31)

| Check | Command | Observed result |
|---|---|---|
| `pstack-demo` remote | `git remote -v`; `git push`; `gh repo view` | `origin https://github.com/jeff-gitcode/pstack-demo.git`; `main` pushed at code-bearing commit `326aa142934978664d3805dc681d4b77cf06d8a1` |
| `pstack-demo` hosted CI (push) | `gh run view 52958587572 --repo jeff-gitcode/pstack-demo` | Run [`52958587572`](https://github.com/jeff-gitcode/pstack-demo/actions/runs/52958587572) on `326aa14`: `completed` / `success`; all 11 steps successful (`Offline tests`, `Target probe`, `Catalog check`, `One-command gate`, `Regression exports`, faulted compare must exit 1, reverted compare must exit 0, plus setup/checkout steps) |
| `pstack-demo` hosted CI (manual dispatch) | `gh workflow run ci.yml --repo jeff-gitcode/pstack-demo --ref main`; `gh run view 52959788758` | Run [`52959788758`](https://github.com/jeff-gitcode/pstack-demo/actions/runs/52959788758) on `a336a4f`: `completed` / `success`, event `workflow_dispatch`; all 11 steps successful |
| `codeflow-demo` hosted CI (bundle/CI) | `gh run view 52958559825 --repo jeff-gitcode/codeflow-demo` | Run [`52958559825`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52958559825) on `3528d5f`: `completed` / `success`; `offline` job passed (including `Validate bundled pack sync`), `deterministic-gate` passed, `live-smoke` skipped because it is manual-dispatch only |
| `codeflow-demo` hosted CI (validation record) | `gh run view 52961175086 --repo jeff-gitcode/codeflow-demo` | Run [`52961175086`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52961175086) on `efd9266`: `completed` / `success`; `offline` and `deterministic-gate` passed, `live-smoke` skipped |
| Plugin validation | `claude plugin validate .claude-plugin/marketplace.json`; `claude plugin validate plugins/jeff-codeflow-poc-template` | Both validation commands exited `0` (`Validation passed`) |
| Source pack sync | `uv run python scripts/sync_plugin_template.py --check` | `bundled assets are in sync (45 template files + 6 prompts; digest f716dd202cd8)`; exit `0` |

Documentation-only commits are excluded by the workflow path filters; code-bearing pushes trigger CI automatically, and `workflow_dispatch` can run it on demand. Generated results remain ignored; the committed `results/sample/` snapshot predates the hosted run.

## Not verified / not applicable

- Documentation-only CI: path filters intentionally exclude docs-only pushes; `workflow_dispatch` verified docs commit `a336a4f` in run `52959788758`. The verified automatic hosted result above is for code-bearing commit `326aa14`; later docs-only commits require manual dispatch if a hosted run is needed.
- GitNexus analysis/impact/detect-changes/wiki/MCP: **NOT VERIFIED** (`gitnexus analyze` timed out twice without producing an index; `gitnexus status` reports `Repository not indexed`).
- CodeGraph MCP integration: **NOT VERIFIED**; only the CodeGraph CLI index/explore path was exercised.
- Generator source-pack long-term freshness on other machines: **NOT VERIFIED** beyond the local symlink, manifest/check, and hosted pack CI observed here.
- UI, browser E2E, Allure, screenshots, video, GIF: **NOT APPLICABLE** (Level A gate only).
- Live model / evaluator judges / calibration: **NOT APPLICABLE** (deterministic target).
- Article card OCR: **NOT VERIFIED** (OCR tooling absent).
- The verifier does not execute cited commands or authenticate artifacts; this is a documented design boundary, not a verified execution layer.
