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

## Final integrated snapshot — Level B and optional layers (2026-12-31)

### Environment and toolchain observed

| Tool | Observed |
|---|---|
| Python / uv / pytest | 3.14.4 / 0.11.7 / 9.2.0 |
| Node / npm | v24.22.3 / 11.19.1 |
| Playwright / allure-playwright / allure-commandline | 1.66.1 / 3.17.0 / 2.46.2 |
| Java | OpenJDK 21.0.13.1 Temurin JRE; `allure --version` → 2.34.1 |
| ffmpeg / ffprobe | 8.0.1 |
| edge-tts | 7.4.2 |
| Ollama / model | 0.21.0; `qwen2.5:7b` local, 4.7 GB |
| Promptfoo | 0.126.0 (Linux npm prefix) |
| CodeGraph / GitNexus | 1.6.4 / 1.6.12 Linux-native |

### Default gate and core evidence

| Check | Observed result |
|---|---|
| `uv run pytest -q` | `171 passed, 2 deselected` |
| `uv run python scripts/probe_target.py` | `32/32 checks passed` |
| `RESULTS_DIR=results/final bash scripts/run_evals.sh` | `exit 0; 171 passed, 2 deselected`; suite `11/11`; Markdown 64 files passed; exact marker |
| Regression compare | faulted exit `1` (11 regressions); reverted exit `0` |
| Retained sample evidence | 16 files, 291,051 bytes under `results/sample/`; `assets/user-journey.gif` 3,806,670 bytes |

### Level B — UI, Playwright, Allure

| Check | Observed result |
|---|---|
| Dashboard backend | `tests/test_ui.py` + `tests/test_config.py`: health, catalog, plan, PASS/BLOCK verify, regression, ports pass |
| Playwright E2E | `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e` → `4 passed (13.9s)`; 6 journey screenshots; 4 traces |
| Allure generation | directory `results/allure-report/`; single-file `results/allure-single.html` 2,632,425 bytes |
| Allure browser verification | single-file `file://` VERIFIED; HTTP directory VERIFIED; Trace Viewer VERIFIED; `4 passed`, `10 screenshots`, `4 traces (trace.trace confirmed)` |
| Verification screenshots | `single-file.png` 26 KB, `directory-http.png` 67 KB, `trace-viewer.png` 189 KB |

### Video and GIF

| Check | Observed result |
|---|---|
| Video generation | 5 chapters; 90.84s; 1280×720 H.264/AAC; 3,113,602 bytes; audio max volume -5.0 dB; 12 captions |
| Captions | 12 SRT cues + 12 VTT cues; burned into video |
| Media checks | `16/16 checks passed`; max volume `-5.0 dB`; 0 black events; 6 distinct sampled chapter frames |
| GIF | 22.75s silent 1280×720 4 fps; 3,806,670 bytes |
| Post-only rebuild | `--post-only` exit `0` in ~9s; re-verification `16/16` |

### Live model, Promptfoo, MCP

| Check | Observed result |
|---|---|
| `probe_live_model.py` | `7/7 checks passed`; `qwen2.5:7b`; latency 10,930 ms; eval_count 96; deterministic BLOCK guards preserved |
| `run_live_workflow.py` | `status: passed`; 15,470 ms total; plan-reviewer 8,372 ms; evidence-auditor 4,197 ms; pass-auditor 2,847 ms; deterministic decisions PASS/BLOCK/BLOCK/PASS |
| `pytest -m live evals/test_live.py -q` | `2 passed in 23.92s` |
| `ollama ps` | `qwen2.5:7b`, 5.4 GB, `28%/72% CPU/GPU`, context 4096 |
| `npm run promptfoo` | 5/5 passed (100%), 0 failed/errors, 29s, 354 completion tokens, local provider, no-cache/no-share |
| `scripts/probe_mcp.py` | `10/10 checks passed` |
| `pytest tests/test_mcp_server.py` | `5 passed` |

### Code intelligence and wiki

| Check | Observed result |
|---|---|
| CodeGraph | `codegraph index .` → 60 files, 674 nodes, 1,561 edges; `Index is up to date`; MCP config installed/unchanged for Claude/Codex/opencode |
| GitNexus | Linux-native fix; `gitnexus analyze . --index-only` → 133 covered files, 1,136 nodes, 1,834 edges, 33 clusters, 46 flows; `SAMPLE_GITNEXUS_STATUS` |
| GitNexus impact | `gitnexus impact run_target --direction upstream` → impactedCount 3, risk LOW, epistemic exact |
| GitNexus wiki | `10 Markdown pages + HTML viewer generated (200.4s)`; retained at `docs/wiki/` |
| GitNexus/CodeGraph MCP | Config written for Claude Code, Codex, opencode; CLI verified; interactive agent MCP client session `MCP_CLIENT_STATUS` |

### Publication

| Check | Observed result |
|---|---|
| Remote push | `main` pushed to `origin` through `cc89e12`; hosted run `52971062758` succeeded |
| Hosted CI — integrated change set | `run 52971062758 on code-bearing cc89e12: success (offline + e2e-allure)` |

## Remaining NOT VERIFIED / boundaries

- Hosted execution of live model, video/GIF, Promptfoo, MCP server, and GitNexus wiki: local-only and not claimed on GitHub Actions.
- Promptfoo semantic model-quality calibration: structural plan-review assertions only.
- Hosted/client MCP handshake from an interactive Claude/Codex/opencode session: config presence and CLI behavior verified; client session not independently exercised.
- Article six-card OCR: not executed (OCR tooling absent).
- Evidence authenticity: verifier validates structured attestations and does not re-execute cited commands or open referenced artifacts.
