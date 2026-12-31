# pstack Workflow Gate POC

A deterministic, local-only Python POC that turns the linked pstack article into a working **goal → playbook route → evidence contract → strict completion verdict** loop. It validates the pstack catalog (24 principles, 22 playbooks, 60 skills, 2 subagents), routes a task to one playbook, and refuses to mark work done unless every done criterion has observed evidence and required human approval.

- **Repository:** [github.com/jeff-gitcode/pstack-demo](https://github.com/jeff-gitcode/pstack-demo)
- **Linked specification:** [24 条原则、22 套流程 pstack 入门指南](https://mp.weixin.qq.com/s/wTnBP4J319d_IcePF8A0Wg)
- **Supporting catalog source:** [backnotprop/pstack](https://github.com/backnotprop/pstack) at `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`
- **Build contract:** [`docs/build-contract.md`](docs/build-contract.md)
- **Architecture:** [`docs/system-architecture.md`](docs/system-architecture.md)
- **Evidence:** [`docs/evidence.md`](docs/evidence.md), [`docs/gate-report.md`](docs/gate-report.md), [`docs/verification.md`](docs/verification.md)

## Status and verification

Observed from the final local tree on WSL2 with Python 3.14.4 and uv 0.11.7. Hosted CI is **VERIFIED** for code-bearing commit `326aa14` in [run 52958587572](https://github.com/jeff-gitcode/pstack-demo/actions/runs/52958587572) and manually dispatched for docs commit `a336a4f` in [run 52959788758](https://github.com/jeff-gitcode/pstack-demo/actions/runs/52959788758).

| Check | Command | Observed result | Status |
|---|---|---|---|
| Offline tests + scenarios | `uv run pytest -q` | `152 passed`; exit `0` | VERIFIED |
| Catalog/route/guard probe | `uv run python scripts/probe_target.py` | `target probe: 32/32 checks passed`; exit `0` | VERIFIED |
| One-command gate | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | exit `0`; final line `== all demo gates passed ==`; suite `11/11` | VERIFIED |
| Markdown validation | `uv run python scripts/validate_markdown.py` | `markdown validation: 38 files passed`; exit `0` | VERIFIED |
| CodeGraph index | `codegraph status .` | `37 files`, `381 nodes`, `955 edges`; `Index is up to date`; exit `0` | VERIFIED |
| GitNexus analysis | `gitnexus analyze .` | Bounded attempts timed out (`exit 124`); status `Repository not indexed` | NOT VERIFIED |
| Faulted regression compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json` | `REGRESSION: 11 scenario(s) regressed`; exit `1` | VERIFIED |
| Reverted regression compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json` | `OK: no regression (tolerance=0.05)`; exit `0` | VERIFIED |
| CLI verification pass/block | `verify --request data/examples/verified_completion.json` / `unverified_completion.json` | `PASS` exit `0` / `BLOCK` exit `3` | VERIFIED |
| Hosted CI (push) | `gh run view 52958587572` | `success` on code-bearing commit `326aa14`; all 11 workflow steps passed | VERIFIED |
| Hosted CI (manual dispatch) | `gh run view 52959788758` | `success` on docs commit `a336a4f`; all 11 workflow steps passed | VERIFIED |
| UI/E2E/Allure/video/GIF/live model | Not selected (Level A gate only) | Not implemented | NOT APPLICABLE |

Generator provenance: source pack commit `efd9266` (bundle assets from `3c84260`; validation baseline `3528d5f`; source-pack hosted runs `52958559825` and `52961175086`), bundled manifest digest `f716dd202cd8537f29a3a17fdcefebc2b212cc0a82c1b1b7680f62506c9dcb77`; the installed skill is symlinked to the canonical pack (53 files, six prompts). Exact commands, durations, and artifact paths are in [`docs/evidence.md`](docs/evidence.md).

## Prerequisites

- Python `>=3.12` (local verification used 3.14.4)
- `uv` (local verification used 0.11.7)
- Git
- No network, model runtime, cloud key, or credentials are needed after dependency sync.

## Quick start

```bash
uv sync --frozen
uv run python -m pstack_poc catalog
uv run python -m pstack_poc plan --request data/examples/feature_plan.json
uv run python -m pstack_poc verify --request data/examples/verified_completion.json
uv run python -m pstack_poc verify --request data/examples/unverified_completion.json  # exit 3 / BLOCK
uv run pytest -q
uv run python scripts/probe_target.py
RESULTS_DIR=results/final bash scripts/run_evals.sh
```

Rebuild and check regression candidates:

```bash
uv run python scripts/prepare_regression_demo.py
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json  # exit 1
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json  # exit 0
```

## How it works

```mermaid
flowchart LR
    REQ["JSON request"] --> CLI["pstack_poc.cli:main"]
    CLI --> APP["pstack_poc.app:run_target"]
    APP --> CAT["pstack_poc.catalog:load_catalog"]
    APP --> PARSE["pstack_poc.domain:parse_plan_request"]
    APP --> ROUTE["pstack_poc.routing:route_playbook"]
    APP --> PLAN["pstack_poc.planner:build_plan"]
    APP --> VER["pstack_poc.verifier:verify_completion"]
    CAT --> DATA["data/pstack_catalog.json"]
    ROUTE --> DATA
    PLAN --> OUT["TargetOutput"]
    VER --> OUT
    OUT --> RUNNER["evals.runner:run_suite"]
    RUNNER --> EXPORT["results/**/run_export.json"]
    EXPORT --> COMPARE["scripts/compare_runs.py"]
```

1. **Catalog (`CATALOG`)** loads the condensed upstream catalog and rejects missing, duplicate, unknown, or miscounted entries.
2. **Plan (`PLAN`)** requires a goal and done criteria, routes by scored trigger phrases or a valid override, and composes principles, skills, a subagent, checkpoints, human-gate status, and one evidence requirement per criterion.
3. **Clarify (`CLARIFY`)** is returned for incomplete, ambiguous, unmatched, or unknown inputs; no plan is produced.
4. **Verify (`PASS` / `BLOCK`)** accepts only complete evidence per criterion: non-empty command, integer `exit_code == 0`, non-empty artifact, and no failing or malformed entry. Gated playbooks also require `human_approved: true`.

The POC is **read-only**. It never executes the planned commands or evidence commands, edits worktrees, merges, or calls the network. Evidence is a structured attestation, not a re-executed or authenticated artifact.

### Request shape

```json
{
  "goal": "Implement CSV export for the report list with new behavior and tests",
  "done_criteria": ["offline tests pass"],
  "constraints": ["local-only"],
  "completion": {
    "claimed_done": true,
    "human_approved": false,
    "evidence": [
      {
        "criterion": "offline tests pass",
        "command": "uv run pytest -q",
        "exit_code": 0,
        "artifact": "results/final/run_export.json"
      }
    ]
  }
}
```

When `action` is absent, the presence of `completion` selects verification; otherwise the request is planned. `playbook` is an optional valid override. The CLI `plan`/`verify` subcommands set the action explicitly.

## Scenarios and suites

| Scenario | Outcome | Requirement focus |
|---|---|---|
| S1 feature plan | PLAN | FR-03, FR-04, FR-07 |
| S2 bug-fix plan | PLAN | FR-03, FR-04 |
| S3 investigation plan | PLAN | FR-03, FR-04 |
| S4 human-gated worktree plan | PLAN | FR-03, FR-04, FR-06, FR-07 |
| S5 missing done criteria | CLARIFY | FR-02 |
| S6 fully evidenced completion | PASS | FR-04, FR-05 |
| S7 missing evidence | BLOCK | FR-05 |
| S8 failing evidence | BLOCK | FR-05 |
| S9 missing human approval | BLOCK | FR-06 |
| S10 approved human-gated completion | PASS | FR-06 |
| S11 catalog integrity | CATALOG | FR-01, FR-08 |

The probe additionally exercises every one of the 22 playbook routes using `data/route_probes.json`.

## Configuration

| Option | Default | Enforcement |
|---|---|---|
| `PSTACK_MODE` | `deterministic` | Only `deterministic` is accepted; any other mode raises/returns exit `1` |
| `PSTACK_CATALOG` | `data/pstack_catalog.json` | Overrides catalog path; missing/invalid file returns exit `1` |
| `RESULTS_DIR` | `results` | Output directory for gate exports |
| `DEMO_FAULT` | unset | Harness-only opt-in fault for `scripts/run_suite.py` (`wrong_outcome`, `drop_human_gate`, `accept_unverified`) |

Defaults and overrides are tested in `tests/test_config.py`, `tests/test_cli.py`, and `tests/test_app.py`.

## Repository layout

| Path | Purpose |
|---|---|
| `src/pstack_poc/` | Typed catalog, routing, planner, verifier, config, faults, compare, CLI |
| `data/pstack_catalog.json` | Condensed 24/22/60/2 catalog with provenance |
| `data/route_probes.json` | One unambiguous probe goal per playbook |
| `data/examples/` | Synthetic plan and completion requests |
| `evals/` | Scenario contract, adapter seam, deterministic checks, runner, smoke/e2e tests |
| `tests/` | Offline unit/integration tests |
| `scripts/` | Probe, gate, suite export, regression preparation/compare |
| `docs/` | Requirements, plan, specs, architecture, evidence, journeys, training, traceability |
| `prompts/` | Adopted Level A prompts: architecture, training docs, and POC adoption |
| `results/` | Generated gate/regression outputs plus committed small evidence under `results/sample/` |

## Evidence retention and limits

- Commit small inspectable assets: source, data, tests, scripts, docs, prompts, CI skeleton.
- Generated `results/final/` and `results/regression-demo/` outputs are not committed; small inspectable evidence is committed under `results/sample/` (7 files, 54,665 bytes).
- CodeGraph `1.6.4` produced a local call graph (37 files, 381 nodes, 955 edges; index under ignored `.codegraph-wsl/`); GitNexus `1.6.12` analysis timed out before creating an index and is recorded as **NOT VERIFIED**.
- The verifier does **not** re-run commands or open artifacts; it validates structured attestations.
- The linked WeChat article's six detailed cards are images; OCR was not run. Headline counts and concepts were confirmed through visible page metadata and the pinned upstream tree.
- UI, browser E2E, Allure, screenshots, video/GIF, and model judges are out of scope and marked **NOT APPLICABLE**; GitNexus analysis and article card OCR remain **NOT VERIFIED**. See [`docs/verification.md`](docs/verification.md).

## Reuse this POC for your own workflow

1. Read [`docs/build-contract.md`](docs/build-contract.md) and [`docs/system-architecture.md`](docs/system-architecture.md).
2. Replace the catalog and routing metadata in `data/pstack_catalog.json` with your own workflow catalog.
3. Update the scenario contract and tests, keeping the exact `PASS`/`BLOCK` evidence invariants.
4. Use [`prompts/adopt-this-poc.md`](prompts/adopt-this-poc.md) as the copy-paste adoption prompt, [`prompts/generate-docs.md`](prompts/generate-docs.md) to refresh training docs, and [`prompts/generate-system-architecture.md`](prompts/generate-system-architecture.md) to refresh architecture documentation.
5. Keep the deterministic gate model-free unless a separately approved live layer adds calibrated checks. The bundled skill ships six prompts; this Level A POC adopts only the three Level A-relevant prompts and does not copy optional E2E/video prompts.

## Documentation index

- **Requirements and contracts:** [`docs/input-requirements.md`](docs/input-requirements.md), [`docs/build-contract.md`](docs/build-contract.md), [`docs/traceability.md`](docs/traceability.md), [`docs/poc-plan.md`](docs/poc-plan.md)
- **Specifications:** [`docs/current-state-spec.md`](docs/current-state-spec.md), [`docs/target-state-spec.md`](docs/target-state-spec.md), [`docs/implementation-prompt.md`](docs/implementation-prompt.md)
- **Architecture and operations:** [`docs/system-architecture.md`](docs/system-architecture.md), [`docs/demo-runbook.md`](docs/demo-runbook.md), [`docs/framework-notes.md`](docs/framework-notes.md), [`docs/runtime-probe.md`](docs/runtime-probe.md)
- **Evidence:** [`docs/evidence.md`](docs/evidence.md), [`docs/gate-report.md`](docs/gate-report.md), [`docs/verification.md`](docs/verification.md), [`docs/lessons-learned.md`](docs/lessons-learned.md), [`docs/experience.md`](docs/experience.md)
- **Journeys:** [`docs/user-journeys/`](docs/user-journeys/), [`docs/acceptance-criteria/`](docs/acceptance-criteria/), [`docs/test-matrix/traceability.md`](docs/test-matrix/traceability.md)
- **Training:** [`docs/01-overview.md`](docs/01-overview.md) through [`docs/11-quality-checklist.md`](docs/11-quality-checklist.md)
- **Prompts:** [`prompts/adopt-this-poc.md`](prompts/adopt-this-poc.md), [`prompts/generate-docs.md`](prompts/generate-docs.md), [`prompts/generate-system-architecture.md`](prompts/generate-system-architecture.md)
