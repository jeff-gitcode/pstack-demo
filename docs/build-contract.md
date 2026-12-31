# Build Contract — pstack Workflow Gate POC

- **Target repository:** `/mnt/d/dev/pstack-demo` (empty at start; Git initialized); published at https://github.com/jeff-gitcode/pstack-demo.
- **Linked specification:** https://mp.weixin.qq.com/s/wTnBP4J319d_IcePF8A0Wg
- **Supporting source:** https://github.com/backnotprop/pstack @ `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`
- **Evidence scope:** Level A gate only.
- **Stack decision:** Python `>=3.12` (`3.14` verified locally), standard library runtime, `uv` + `uv.lock`, `pytest` for offline tests.
- **Policy:** Local-only, deterministic, zero runtime dependencies, synthetic fixtures, no secrets or real PII.
- **Generator pack provenance:** `codeflow-demo` source pack head `efd9266` (bundle assets from `3c84260`; validation baseline `3528d5f`); source-pack hosted CI runs `52958559825` (`3528d5f`) and `52961175086` (`efd9266`) succeeded; installed skill symlinked to the canonical pack; bundled manifest `bundle_digest` `f716dd202cd8537f29a3a17fdcefebc2b212cc0a82c1b1b7680f62506c9dcb77` (45 template files + 6 prompts).

## Decision record

| Decision | Choice | Rationale |
|---|---|---|
| Language/runtime | Python `>=3.12`, `.python-version` = `3.14` | User selected Python + uv; matches local verified interpreter |
| Dependency manager | `uv` with committed `uv.lock` | Reproducible local installs |
| Test framework | `pytest` (dev group) | Deterministic offline tests; no model evaluators |
| Domain scope | pstack catalog validation, playbook routing/planning, evidence verification | Captures the article's goal → workflow → verified result contract |
| Target runtime | Standard library, deterministic | Local-only; no model or network dependency |
| Data/fixtures | Condensed `data/pstack_catalog.json` and synthetic request/evidence JSON | Grounded in pinned upstream; no full copied skills |
| Human gates | Required for `shipping`, `autopilot-full`, `autopilot-stack`, `worktree-cleanup` | These upstream paths merge, hand off, or delete state; decision marked `INFERRED` |
| Evidence semantics | Structured local attestation, not re-executed | Keeps verifier read-only and deterministic; limitation recorded |
| UI/E2E/report | Out of scope | Level A gate only; no UI requested |
| Video/GIF | Out of scope | Level A gate only; not requested |
| Live model/evaluators | Out of scope | Deterministic POC; not applicable |
| CI | `.github/workflows/ci.yml` with explicit offline tests, target probe, catalog check, one-command gate, regression exports, faulted/reverted compares | Hosted push run `52958587572` on code-bearing commit `326aa14` and manual-dispatch run `52959788758` on docs commit `a336a4f` both succeeded; all 11 steps passed each |
| Evidence retention | Commit 7 small files under `results/sample/` (54,665 bytes); generated `results/final/` and `results/regression-demo/` remain ignored | Keeps repository inspectable and small without committing regenerated outputs |
| Code intelligence | CodeGraph CLI `1.6.4` index/explore; GitNexus CLI `1.6.12` analyze attempted | CodeGraph verified (37 files, 381 nodes, 955 edges); GitNexus analyze timed out with no index, marked `NOT VERIFIED` |
| Reusable prompts | Adopt 3 Level A prompts: `adopt-this-poc.md`, `generate-docs.md`, `generate-system-architecture.md` | Bundled skill ships 6 prompts; optional E2E/video prompts are not copied because those layers are out of scope |

## Repository and layer mapping

| Contract item | Path |
|---|---|
| Domain config | `src/pstack_poc/config.py` |
| Catalog loader/validator | `src/pstack_poc/catalog.py` |
| Domain models | `src/pstack_poc/domain.py` |
| Router | `src/pstack_poc/routing.py` |
| Planner | `src/pstack_poc/planner.py` |
| Verifier | `src/pstack_poc/verifier.py` |
| App dispatch | `src/pstack_poc/app.py` |
| Fault injection | `src/pstack_poc/faults.py` |
| Output/run records | `src/pstack_poc/run_context.py` |
| Regression comparator | `src/pstack_poc/compare.py` |
| CLI | `src/pstack_poc/cli.py`, `src/pstack_poc/__main__.py` |
| Scenarios/adapter/checks | `evals/scenarios.py`, `evals/adapter.py`, `evals/checks.py`, `evals/runner.py` |
| Offline/suite tests | `tests/`, `evals/test_smoke.py`, `evals/test_e2e.py` |
| Probes/gate/regression | `scripts/probe_target.py`, `scripts/run_evals.sh`, `scripts/run_suite.py`, `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py`, `scripts/validate_markdown.py` |
| Synthetic data | `data/pstack_catalog.json`, `data/route_probes.json`, `data/examples/` |
| Reusable prompts | `prompts/adopt-this-poc.md`, `prompts/generate-docs.md`, `prompts/generate-system-architecture.md` |
| Retained sample evidence | `results/sample/` (7 files; generated outputs remain ignored) |

## Canonical command manifest

| Entry point | Purpose | Required behavior |
|---|---|---|
| `uv run pytest -q` | Offline unit + deterministic scenario tests | Exit `0` only when all pass; `e2e`/`live` markers deselected |
| `uv run python scripts/probe_target.py` | Catalog, 22-playbook routing, and guard probe | Exit `0` only when all probe checks pass |
| `RESULTS_DIR=results/final bash scripts/run_evals.sh` | One-command gate | Sets deterministic mode, runs tests, probe, scenario suite; exit `0` only on success; final line exactly `== all demo gates passed ==` |
| `uv run python scripts/prepare_regression_demo.py` | Build regression exports | Writes `baseline.json`, `faulted.json`, `reverted.json` under `results/regression-demo/` |
| `uv run python scripts/compare_runs.py <baseline> <candidate>` | Regression compare | Exit `0` with no regression; exit `1` on pass-to-fail, missing scenario, or score drop beyond `--tolerance` (default `0.05`) |
| `uv run python scripts/run_suite.py --export <path>` | Deterministic suite export | Exit `0` only when all scenarios pass; writes run record |
| `uv run python scripts/validate_markdown.py` | Markdown quality validation | Exit `0` only when relative links, tables, code fences, and placeholders validate |
| `codegraph status .` / `codegraph explore "<query>" -p .` | Local call-graph evidence | Exit `0` on a current local index; stats and query flow recorded in `docs/system-architecture.md`; generated index ignored |
| `uv run python -m pstack_poc catalog` | Catalog integrity/provenance | Exit `0` when counts and references validate; otherwise exit `1` |
| `uv run python -m pstack_poc plan --request data/examples/feature_plan.json` | Plan demo | Prints plan; exit `0` |
| `uv run python -m pstack_poc verify --request data/examples/verified_completion.json` | Verification demo | Prints `PASS`; exit `0` |
| `uv run python -m pstack_poc verify --request data/examples/unverified_completion.json` | Negative verification demo | Prints `BLOCK`; exit `3` |

## Configuration truth

| Option | Default | Behavior |
|---|---|---|
| `PSTACK_MODE` | `deterministic` | Only `deterministic` is supported; any other value raises/rejects |
| `PSTACK_CATALOG` | `<repo>/data/pstack_catalog.json` | Overrides catalog path; missing/invalid file fails clearly |
| `RESULTS_DIR` | `<repo>/results` | Output directory used by runner/scripts |

`DEMO_FAULT` is an opt-in harness input read only by `scripts/run_suite.py` for negative-control exports; it is not normal application configuration.

## Data contracts

| Artifact | Required fields |
|---|---|
| Scenario | `id`, `input`, `expected_outcome`, `checks`, `requirement_ids`, `metadata` |
| Target output | `answer`, `decision`, `data`, optional `tools_called`, `retrieval_context`, `context`, `plan`, `run_id` |
| Plan data | `action`, `goal`, `done_criteria`, `constraints`, `playbook`, `principles`, `skills`, `subagent`, `human_gate`, `steps`, `verification_contract`, `side_effects`, `execution` |
| Evidence entry | `criterion`, `command`, `exit_code` (integer), `artifact` |
| Run record | `run_id`, `timestamp`, `mode`, `fault`, `scenarios`, `summary` |
| Catalog | `provenance`, `counts`, `principles`, `playbooks`, `skills`, `subagents` |

## Regression tolerance

Default tolerance is `0.05`, matching the template reference. Scenario scores are `1.0` for pass and `0.0` for fail; the faulted candidate changes all scenarios to fail, and the reverted candidate restores all passes.

## Out-of-scope layers (recorded omissions)

- **Model-based evaluators/judge calibration:** not applicable; deterministic rules and exact checks only.
- **Trajectory/component/conversational suites:** not applicable; no real model trace/tool call data exists.
- **UI, browser E2E, Allure, screenshots:** not selected by Level A scope.
- **Walkthrough video/GIF:** not selected.
- **Live model runtime:** not selected; no local/cloud model is invoked.
- **Hosted CI:** verified by push run `52958587572` on code-bearing commit `326aa14` and manual-dispatch run `52959788758` on docs commit `a336a4f`; documentation-only commits are excluded by workflow path filters, while code-bearing pushes trigger CI and `workflow_dispatch` can run it on demand. GitNexus analysis, CodeGraph MCP, and card OCR remain `NOT VERIFIED`.

## Evidence retention policy

- Commit small inspectable artifacts: source, fixtures, tests, docs, scripts, CI workflow, and `results/sample/`.
- `results/sample/` retains 7 observed files (54,665 bytes): `catalog.json`, `feature-plan.json`, `verify-pass.json`, `verify-block.json`, `run_export.json`, `codegraph-status.txt`, `gitnexus-status.txt`.
- `results/final/` and `results/regression-demo/` are generated and gitignored; code-intelligence trees (`.codegraph/`, `.codegraph-wsl/`, `.gitnexus/`) and tool-vendored skill docs are ignored/excluded from authored-Markdown validation.
- Record exact observed commands, complete test count, duration, exit code, and artifact paths in `docs/evidence.md` and `docs/gate-report.md`.
- Never commit downloaded article HTML or upstream clones; cite URL, access result, and pinned commit only.
