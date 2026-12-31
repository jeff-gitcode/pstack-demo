# System Architecture — pstack Workflow Gate POC

- **Document date:** 2026-12-31
- **Specification URL:** https://mp.weixin.qq.com/s/wTnBP4J319d_IcePF8A0Wg
- **Specification title:** 24 条原则、22 套流程 pstack 入门指南 (`薛定谔爱编程`)
- **Supporting source:** https://github.com/backnotprop/pstack @ `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44` (mirror of `cursor/plugins/pstack`)
- **Local repository:** `/mnt/d/dev/pstack-demo` (`origin`: https://github.com/jeff-gitcode/pstack-demo); architecture refreshed from the implementation commits through the Level A backfill change set
- **Scope:** Parts I–IV (system architecture, detailed design, user journeys, verification tooling)
- **Method:** `jeff-explore-code-skill` checklist was applied with the refreshed `prompts/generate-system-architecture.md`. Evidence combined CodeGraph CLI `1.6.4` (`init`, `sync`, `status`, `explore`), targeted static reads, the pinned upstream tree, Git history, observed command outputs, and a bounded GitNexus CLI `1.6.12` attempt. GitNexus produced no index and is marked **NOT VERIFIED**.

## Evidence availability

| Evidence source | Availability | Notes |
|---|---|---|
| Linked article | VERIFIED (text metadata + headings) | Default fetch hit WeChat environment verification; mobile WeChat UA returned HTTP 200 with title, author, summary metadata, and the six-card list. Cards are images and OCR was not run. |
| Upstream catalog | VERIFIED | Shallow clone at `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`; counts 24/22/60/2 observed with `find`/`wc`. |
| Repository source | VERIFIED | Direct reads and line-numbered excerpts of `src/`, `evals/`, `scripts/`, `tests/`. |
| Git history | VERIFIED | Commits from baseline through the docs evidence series; `origin/main` pushed; push run `52958587572` succeeded on `326aa14` and manual-dispatch run `52959788758` succeeded on `a336a4f`; no PR metadata. |
| Generator pack | VERIFIED | `codeflow-demo` source-pack head `efd9266` (bundle assets from `3c84260`; validation baseline `3528d5f`); pack hosted CI runs `52958559825` and `52961175086` succeeded; `sync_plugin_template.py --check` → 45 template files + 6 prompts, digest `f716dd202cd8`; installed skill symlink resolves to the canonical 53-file pack. |
| Runtime evidence | VERIFIED | Offline tests, probe, one-command gate, CLI, and regression compare observed locally on 2026-12-31. |
| Code intelligence | PARTIAL | CodeGraph CLI 1.6.4 index and explore verified (37 files, 381 nodes, 955 edges). GitNexus 1.6.12 `analyze` timed out twice with no index; GitNexus claims remain **NOT VERIFIED**. |
| Article card body text | NOT VERIFIED | Six detail cards are images; OCR tools were absent. Headline counts and concepts were corroborated through upstream source. |

### CodeGraph and GitNexus evidence

- `codegraph --version` → `1.6.4`. `codegraph init --local-only -y .` indexed 37 files with 379 nodes and 951 edges; after the backfill code change, `codegraph sync .` synced 2 changed files and `codegraph status .` reported **37 files, 381 nodes, 955 edges**, `Index is up to date` (captured in `results/sample/codegraph-status.txt`).
- `codegraph explore "run_target build_plan verify_completion route_playbook" -p .` returned the flow `run_target (src/pstack_poc/app.py:64) → verify_completion (src/pstack_poc/verifier.py:21) → build_plan (src/pstack_poc/planner.py:21) → route_playbook (src/pstack_poc/routing.py:27)`, 17 symbols across 4 files, with callers/tests for each symbol.
- CodeGraph chose `.codegraph-wsl/` because the repository is on a Windows drive under WSL; the directory is gitignored.
- GitNexus `1.6.12`: `gitnexus analyze .` exceeded a 120 s command window, and a bounded retry (`--index-only --skip-skills --no-stats --workers 2 --verbose`, 140 s) exited `124` with no index. `gitnexus status` reported `Repository not indexed` (captured in `results/sample/gitnexus-status.txt`). GitNexus MCP, impact, detect-changes, and wiki outputs are **NOT VERIFIED**.

# Part I — System Architecture

## Architecture summary

The POC is a single-process, deterministic, standard-library Python application. `pstack_poc.cli:main` loads a JSON request and delegates to `pstack_poc.app:run_target`. The app validates environment mode/faults, loads the local catalog at the data boundary, parses the task request, and dispatches either to plan composition or completion verification. Routing and planning are pure functions over the validated catalog; verification reuses the planner and applies strict per-criterion evidence and human-gate rules.

The system deliberately has no model, network, database, UI, or subprocess execution path. Its only side effect is printing JSON/error text and, through test/regression scripts, writing generated run exports under `RESULTS_DIR`.

## Component diagram

```mermaid
flowchart LR
    CLI["pstack_poc.cli:main"] --> APP["pstack_poc.app:run_target"]
    APP --> CFG["pstack_poc.config:get_settings"]
    APP --> CAT["pstack_poc.catalog:load_catalog"]
    APP --> DOM["pstack_poc.domain:parse_plan_request"]
    APP --> ROUTE["pstack_poc.routing:route_playbook"]
    APP --> PLAN["pstack_poc.planner:build_plan"]
    APP --> VER["pstack_poc.verifier:verify_completion"]
    APP --> FAULT["pstack_poc.faults:apply_terminal_fault"]
    PLAN --> ROUTE
    VER --> PLAN
    CAT --> JSON["data/pstack_catalog.json"]
    ROUTE --> CAT
    EVAL["evals.runner:run_suite"] --> ADAPTER["evals.adapter:make_case_for"]
    ADAPTER --> APP
    ADAPTER --> CHECK["evals.checks:evaluate_case"]
    EVAL --> SCEN["evals.scenarios:all_scenarios"]
    EVAL --> EXPORT["results/**/run_export.json"]
    COMPARE["pstack_poc.compare:compare_records"] --> EXPORT
    SCRIPT["scripts/compare_runs.py"] --> COMPARE
    GATE["scripts/run_evals.sh"] --> EVAL
    GATE --> PROBE["scripts/probe_target.py"]
    GATE --> PYTEST["pytest"]
```

## Module inventory

| Module/path | Responsibility | Key symbols and evidence |
|---|---|---|
| `src/pstack_poc/config.py` | Read and enforce environment settings | `Settings` (`config.py:13`), `get_settings` (`config.py:20`), `ensure_supported_mode` (`config.py:32`) |
| `src/pstack_poc/domain.py` | Typed catalog/request model and expected counts | `EXPECTED_COUNTS`, `CatalogError` (`domain.py:24`), `RequestError` (`domain.py:28`), `Catalog` (`domain.py:66`), `parse_plan_request` (`domain.py:103`) |
| `src/pstack_poc/catalog.py` | Boundary parsing/validation of compressed upstream catalog | `parse_catalog` (`catalog.py:154`), count checks (`catalog.py:188-195`), reference validation (`catalog.py:206`), `load_catalog` (`catalog.py:210`), `catalog_summary` (`catalog.py:222`) |
| `src/pstack_poc/routing.py` | Phrase-score routing with override and tie clarification | `RouteResult` (`routing.py:11`), `route_playbook` (`routing.py:27`), override (`routing.py:39-46`), scoring (`routing.py:48-58`), tie guard (`routing.py:68-75`) |
| `src/pstack_poc/planner.py` | Compose playbook plan, principles, skills, steps, evidence contract | `build_plan` (`planner.py:21`), routing call (`planner.py:28`), human gate (`planner.py:44-49`), steps (`planner.py:51-83`), criteria (`planner.py:85-92`) |
| `src/pstack_poc/verifier.py` | Strict completion evidence and approval gate | `verify_completion` (`verifier.py:21`), evidence list check (`verifier.py:47-48`), per-criterion loop (`verifier.py:76-128`), human gate (`verifier.py:134-135`), decision (`verifier.py:137-139`) |
| `src/pstack_poc/app.py` | Request dispatch and output construction | `run_target` (`app.py:64`), catalog branch (`app.py:91-100`), implicit action (`app.py:107`), plan/verify branches (`app.py:112-136`), clarify handling (`app.py:137-139`) |
| `src/pstack_poc/faults.py` | Opt-in negative-control fault registry | `FAULTS`, `validate_fault` (`faults.py:10`), `apply_terminal_fault` (`faults.py:15`) |
| `src/pstack_poc/cli.py` | Argument parsing, JSON output, exit codes | exit constants (`cli.py:14-17`), `_exit_code` (`cli.py:20`), `main` (`cli.py:57-73`) |
| `src/pstack_poc/compare.py` | Regression diff over run exports | `compare_records` (`compare.py:8`) |
| `src/pstack_poc/run_context.py` | Target and run-record contracts | `TargetOutput` (`run_context.py:10`), `RunRecord` (`run_context.py:34`) |
| `evals/scenarios.py` | 11 deterministic scenario contracts | `Scenario` (`scenarios.py:10`), `SCENARIOS`, `all_scenarios` (`scenarios.py:287`) |
| `evals/adapter.py` | Scenario-to-target seam | `EvaluationCase` (`adapter.py:14`), `make_case_for` (`adapter.py:24`) |
| `evals/checks.py` | Exact outcome/path checks | `get_path` (`checks.py:20`), `evaluate_case` (`checks.py:41`) |
| `evals/runner.py` | Deterministic suite execution/export | `run_suite` (`runner.py:17`) |
| `data/pstack_catalog.json` | Condensed 24/22/60/2 catalog + provenance | Counts and references validated by `tests/test_catalog.py` |
| `data/route_probes.json` | 22 unique route-probe goals | Used by `scripts/probe_target.py` and `tests/test_routing.py` |
| `scripts/` | Probe, gate, export, regression preparation/compare | `probe_target.py:22`, `run_suite.py:19`, `compare_runs.py:18`, `prepare_regression_demo.py:17`, `run_evals.sh` |

## Entry points and call chains

| Entry point | Surface | Observed exit behavior |
|---|---|---|
| `uv run python -m pstack_poc catalog` | CLI | `0` with valid catalog; `1` on missing/invalid catalog or unsupported mode |
| `uv run python -m pstack_poc plan --request PATH` | CLI | `0` for `PLAN`; `2` for `CLARIFY`; `1` for malformed/missing request or config error |
| `uv run python -m pstack_poc verify --request PATH` | CLI | `0` for `PASS`; `3` for `BLOCK`; `2` for `CLARIFY`; `1` for error |
| `uv run python -m pstack_poc run --request PATH` | CLI | Dispatches by request `action` or presence of `completion` |
| `pstack_poc.app:run_target` | Python API | Returns `TargetOutput`; raises `CatalogError`/`ValueError` for boundary/config failures |
| `RESULTS_DIR=results/final bash scripts/run_evals.sh` | Gate | Runs tests, probe, suite export; exits `0` only when all succeed; prints exact final marker |
| `scripts/probe_target.py` | Probe | Checks catalog, 22 routes, overrides/guards, PASS/BLOCK/human gate, read-only plan |
| `scripts/prepare_regression_demo.py` + `compare_runs.py` | Regression | Exports baseline/faulted/reverted; compare exits `1` on regression, `0` otherwise |

### Call chain 1 — plan request

```mermaid
sequenceDiagram
    participant U as User
    participant C as pstack_poc.cli:main
    participant A as pstack_poc.app:run_target
    participant G as config.get_settings
    participant L as catalog.load_catalog
    participant P as domain.parse_plan_request
    participant R as routing.route_playbook
    participant B as planner.build_plan
    U->>C: plan --request feature_plan.json
    C->>A: run_target(request with action=plan)
    A->>G: load/validate deterministic mode
    A->>L: load_catalog(PSTACK_CATALOG)
    L-->>A: validated Catalog (24/22/60/2)
    A->>P: validate goal, done criteria, constraints, override
    P-->>A: PlanRequest
    A->>B: build_plan(catalog, plan_request)
    B->>R: route_playbook(goal, override)
    R-->>B: Playbook + matched triggers + selection
    B-->>A: plan data + evidence contract
    A-->>C: TargetOutput(decision=PLAN)
    C-->>U: JSON output; exit 0
```

### Call chain 2 — completion verification

```mermaid
sequenceDiagram
    participant U as User
    participant C as pstack_poc.cli:main
    participant A as pstack_poc.app:run_target
    participant V as verifier.verify_completion
    participant B as planner.build_plan
    participant E as Evidence + human gate
    U->>C: verify --request completion.json
    C->>A: run_target(request with action=verify)
    A->>V: verify_completion(catalog, plan_request, completion)
    V->>B: build_plan(...) for playbook + human-gate requirement
    B-->>V: plan
    V->>E: validate every criterion; reject failing/malformed/missing entries
    E-->>V: per-criterion status + gaps
    V-->>A: decision PASS or BLOCK + reasons
    A-->>C: TargetOutput
    C-->>U: JSON output; exit 0 or 3
```

## Run lifecycle, state, and failure handling

1. **Boundary validation:** `get_settings` reads env; `ensure_supported_mode` and `validate_fault` reject unsupported values. Non-object requests return `CLARIFY`.
2. **Catalog load:** JSON is parsed and validated; actual and declared counts must equal 24/22/60/2; IDs must be unique; all cross-references must resolve (`catalog.py:154-207`).
3. **Request parse:** goal, criteria, constraints, and override are validated and normalized (`domain.py:103-151`). Failures become `RequestError` and are mapped to `CLARIFY`.
4. **Routing:** explicit override wins; otherwise phrase containment is scored by squared word count; zero matches or ties become `CLARIFY` (`routing.py:27-87`).
5. **Planning:** outputs are composed from catalog metadata and request criteria; no state is mutated (`planner.py:21-113`).
6. **Verification:** completion defaults `claimed_done=true`; each done criterion must have at least one valid evidence entry and no invalid/failing entries; required gates need `human_approved is True`; any gap produces `BLOCK` (`verifier.py:21-166`).
7. **Output:** `TargetOutput.to_dict()` is printed as JSON; exit status maps from the decision (`cli.py:20-27,57-73`).
8. **Harness:** `run_suite` exports run metadata/scenario rows; compare detects pass-to-fail and score drops over tolerance (`compare.py:8-65`).

Failure taxonomy: `CatalogError` (missing/malformed/invalid catalog), `RequestError` (clarification), unsupported mode/fault (`ValueError`), missing/malformed request file (`ValueError` at CLI boundary), and expected gate decisions `BLOCK`/`CLARIFY` (non-zero exits without exceptions).

## Data, configuration, and interface contracts

- **Catalog:** provenance fields, exact counts, 24 principles, 22 playbooks, 60 skills, 2 subagents; each playbook carries triggers, skills, principles, subagent, checkpoints, and human-gate flag.
- **Plan:** goal, criteria, constraints, selected playbook, principles, skills, subagent, human gate, ordered steps, per-criterion evidence contract, `side_effects: []`, deterministic execution metadata.
- **Verification:** completion object with `claimed_done`, `human_approved`, and evidence entries `{criterion, command, exit_code, artifact}`; output includes per-criterion status and gaps.
- **Configuration:** `PSTACK_MODE`, `PSTACK_CATALOG`, `RESULTS_DIR` in `config.py:20-30`; `DEMO_FAULT` only in `scripts/run_suite.py:22-26`.
- **Observability:** no tracing/log store; JSON decisions, per-criterion reasons, run exports, and script stdout/stderr are the audit surface.

## Dependencies and runtime topology

- Runtime dependencies: Python standard library only (`pyproject.toml`); dev dependency: `pytest`.
- Build backend: `uv_build`; lockfile: `uv.lock`.
- Topology: one local process; no ports, services, databases, network calls, model runtimes, or credentials.
- Generated outputs: `results/final/*` and `results/regression-demo/*` are ignored by Git; 7 small evidence files under `results/sample/` are committed. Code-intelligence trees `.codegraph-wsl/` and `.gitnexus/` are ignored.

## Tests, probes, and verification evidence

| Layer | Observed result | Source |
|---|---|---|
| Offline unit + scenario tests | `152 passed`; exit `0` | `docs/evidence.md` |
| Target probe | `32/32 checks passed`; exit `0` | `scripts/probe_target.py`, `docs/evidence.md` |
| Gate | exit `0`; suite `11/11`; exact marker | `docs/gate-report.md` |
| Regression | faulted exit `1` (11 regressions); reverted exit `0` | `docs/gate-report.md` |
| CLI demos | catalog/plan/pass exit `0`; unverified verify exit `3` | `docs/evidence.md` |
| Markdown validation | `38 files passed`; exit `0` | `docs/evidence.md` |
| CodeGraph CLI | 37 files, 381 nodes, 955 edges; explore flow returned call path and blast radius | `results/sample/codegraph-status.txt`, `docs/evidence.md` |
| GitNexus CLI | `analyze` timed out (`exit 124`); `Repository not indexed` | `results/sample/gitnexus-status.txt` (**NOT VERIFIED**) |
| Sample evidence retention | 7 files, 54,665 bytes committed under `results/sample/` | `docs/evidence.md`, `docs/verification.md` |
| Hosted CI | `success`; all 11 workflow steps passed | [Run 52958587572](https://github.com/jeff-gitcode/pstack-demo/actions/runs/52958587572) on `326aa14` (push) and [run 52959788758](https://github.com/jeff-gitcode/pstack-demo/actions/runs/52959788758) on `a336a4f` (`workflow_dispatch`) |

## Git history context

- `6aa8f24` — empty repository baseline.
- `d8fe8d4` — `AGENTS.md` and `CLAUDE.md`.
- `5732a3f` — Step 0 requirements, build contract, plan/specs.
- `16f86d5` — catalog, implementation, scenarios, tests, probe, gate, regression, CI skeleton.
- `origin` is `https://github.com/jeff-gitcode/pstack-demo.git`; `main` was pushed at code-bearing commit `326aa14` and subsequent docs evidence commits. Hosted CI run `52958587572` succeeded on `326aa14`; manual-dispatch run `52959788758` succeeded on docs commit `a336a4f`. Documentation-only commits are excluded by workflow path filters; use `workflow_dispatch` for a docs-only run. No PRs exist.

## Technical debt, risks, unknowns, and NOT VERIFIED items

| Item | Evidence | Impact / mitigation |
|---|---|---|
| Evidence is attestation-only | `verifier.py:76-128` checks fields but does not run commands/open artifacts | A caller can claim a command; use this POC for workflow structure, not trustless auditing. Documented in README/requirements. |
| Trigger routing is phrase-based | `routing.py:48-75`; ties clarify | Atypical wording can miss or tie; override exists and probe covers all 22 canonical routes. |
| Human-gate mapping is inferred | `data/pstack_catalog.json`; `docs/input-requirements.md` | Gated set may be broader in real operations; metadata is editable and traced as `INFERRED`. |
| Condensed catalog, not full skills | Provenance derivation field; no upstream skill text copied | POC demonstrates orchestration contracts; full skill prose is upstream's responsibility. |
| Article cards not OCRed | Access record above | Headline facts corroborated by upstream; detailed card wording **NOT VERIFIED**. |
| GitNexus analysis unavailable | `gitnexus analyze` timed out twice (`exit 124`); status `Repository not indexed` | GitNexus impact/detect-changes/wiki claims are **NOT VERIFIED**; CodeGraph covers verified call-chain/impact evidence. |
| Hosted CI on docs-only commits | Push run `52958587572` verified on `326aa14`; manual-dispatch run `52959788758` verified on `a336a4f` | Docs-only pushes are excluded by path filters; use `workflow_dispatch` if CI must run on a docs commit. |
| UI/E2E/video/live layer | Out of Level A scope | **NOT APPLICABLE** for this build. |

## Required-evidence checklist

- [x] Entry points and call chains traced from actual source.
- [x] Dependencies and runtime topology identified from manifest/source.
- [x] Tests, probe, gate, CLI, and regression outcomes observed and recorded.
- [x] Git history and remote/hosted limitations stated.
- [x] CodeGraph CLI call path/blast radius cited; GitNexus timeout and MCP limitations recorded as **NOT VERIFIED**.
- [x] Evidence vs inference vs NOT VERIFIED separated.
- [x] Mermaid diagrams use actual symbol/module names.
- [x] Limits and risks recorded.

# Part II — System Detailed Design

## Domain and data model

```mermaid
classDiagram
    class Catalog {
      +dict provenance
      +dict counts
      +tuple principles
      +tuple playbooks
      +tuple skills
      +tuple subagents
      +playbook(id)
      +principle(id)
      +subagent(id)
    }
    class Playbook {
      +str id
      +str title
      +str purpose
      +tuple triggers
      +tuple skills
      +tuple principles
      +str subagent
      +tuple checkpoints
      +bool human_gate
    }
    class Principle {
      +str id
      +str skill
      +str name
      +str apply_when
    }
    class Subagent {
      +str id
      +str name
      +str role
    }
    class PlanRequest {
      +str goal
      +tuple done_criteria
      +tuple constraints
      +str playbook_override
    }
    class TargetOutput {
      +str answer
      +str decision
      +dict data
    }
    Catalog "1" o-- "24" Principle
    Catalog "1" o-- "22" Playbook
    Catalog "1" o-- "2" Subagent
```

Invariants: counts exactly 24/22/60/2; unique IDs; playbook references resolve to existing skills/principles/subagents; done criteria are non-empty and deduplicated by case-insensitive normalized key; decisions belong to the documented enum (except opt-in fault outputs).

## Routing algorithm and decision table

`route_playbook(catalog, goal, override)` (`routing.py:27-87`):

1. If override is set, return it with `selection=manual_override`, or raise `RequestError` for unknown ID.
2. Casefold the normalized goal; for each playbook collect trigger phrases contained in the goal.
3. Score = sum of squared word counts of matched phrases (`routing.py:49-58`), favoring specific multi-word phrases.
4. Sort by descending score then playbook ID.
5. Zero scored playbooks → `RequestError` (clarify). More than one at top score → `RequestError` (ambiguous).
6. Otherwise return the single top playbook and matched triggers.

| Input condition | Result | Exit |
|---|---|---|
| Explicit valid playbook | `PLAN` with override | `0` |
| Explicit unknown playbook | `CLARIFY` | `2` |
| Unique highest trigger score | `PLAN` with matched triggers | `0` |
| No trigger match | `CLARIFY` | `2` |
| Tied top score | `CLARIFY` naming tied playbooks | `2` |

## Evidence-gate algorithm and decision table

`verify_completion` (`verifier.py:21-166`):

1. Build the same plan to derive playbook and human-gate requirement.
2. If `claimed_done` is `false` or non-boolean, add a gap.
3. Require `evidence` to be a list. For each entry: non-object or missing criterion → malformed gap; unknown criterion → ignored with count; known criterion → validate command, artifact, and integer exit code.
4. Per criterion: no entries → `missing`; any invalid field → `malformed`; any non-zero exit → `failed`; otherwise `verified`. A criterion with both passing and failing entries is still `failed`.
5. Required human gate without `human_approved is True` → `human_approval_missing`.
6. `PASS` only when gaps are empty; else `BLOCK`. Fault `accept_unverified` overrides to `PASS` for negative-control testing only.

| Condition | Criterion status | Decision |
|---|---|---|
| Every criterion has complete zero-exit evidence, gate satisfied/not required | `verified` | `PASS` |
| No evidence for a criterion | `missing` | `BLOCK` |
| Non-zero integer exit code | `failed` | `BLOCK` |
| Missing command/artifact, non-integer/boolean exit code | `malformed` | `BLOCK` |
| Required gate, `human_approved != true` | n/a | `BLOCK` |
| `claimed_done == false` | n/a | `BLOCK` |

## Error and exit-code catalog

| Error/decision | Source | CLI exit | Recovery |
|---|---|---|---|
| `CATALOG`, `PLAN`, `PASS` | `cli.py:21-22` | `0` | None |
| `CLARIFY` from `RequestError` | `cli.py:23-24`, `app.py:137-139` | `2` | Add missing goal/criteria, valid override, or clearer goal |
| `BLOCK` | `cli.py:25-26` | `3` | Add complete zero-exit evidence or required approval |
| Catalog unreadable/invalid | `catalog.py:210-219` | `1` | Fix `PSTACK_CATALOG` or catalog data |
| Unsupported mode | `config.py:32-36` | `1` | Use `PSTACK_MODE=deterministic` |
| Unknown fault | `faults.py:10-12` | `1` | Use registered fault or unset |
| Request file unreadable/invalid JSON | `cli.py:30-37` | `1` | Fix path/JSON |

## Faults and negative controls

| Fault | Implementation hook | Scenarios expected to fail | Observed baseline suite with fault |
|---|---|---|---|
| `wrong_outcome` | `faults.py:15-24` terminal override | All 11 | `0/11 passed`; compare exit `1` |
| `drop_human_gate` | `planner.py:46-49` | S4, S9, S10 | Unit test asserts exact set |
| `accept_unverified` | `verifier.py:138-139,154-155` | S7, S8, S9 | Unit test asserts exact set |

## Determinism, performance, and resource analysis

- All collections preserve catalog order; routing sorts by score then ID; criterion matching has no randomness.
- No I/O beyond reading the catalog/request JSON and writing exports from harness scripts; latency is dominated by process startup and pytest collection.
- No concurrency, network, persistence, or shared mutable state.
- Determinism is tested by repeated baseline runs in `tests/test_runner.py`.

## Design rationale traceability

| Requirement | Design response | Source |
|---|---|---|
| FR-01 catalog integrity | Typed parsing, declared+actual count checks, uniqueness, reference validation | `catalog.py:154-207` |
| FR-02 clarification | Boundary validation and `RequestError` → `CLARIFY` | `domain.py:103-151`, `app.py:137-139` |
| FR-03 routing | Data-driven triggers, score, tie guard, override | `routing.py:27-87` |
| FR-04 plan composition | Catalog-derived plan and per-criterion evidence contract | `planner.py:21-113` |
| FR-05 evidence gate | Per-criterion completeness/status and fail-closed decision | `verifier.py:76-139` |
| FR-06 human gates | Playbook metadata + explicit boolean approval | `planner.py:44-49`, `verifier.py:132-135` |
| FR-07 read-only | Pure functions; no subprocess/network; `side_effects: []` | `planner.py:94-112`, `verifier.py:157-166` |
| FR-08 deterministic export | No randomness in app; runner writes structured records | `evals/runner.py:17-72` |

# Part III — User Journeys

The POC is CLI/API-only; journeys are terminal interactions, not UI flows.

## Actors

- **Developer/operator:** supplies goal, criteria, constraints, and evidence.
- **Reviewer/verifier:** checks `BLOCK` reasons and regression comparisons.
- **Verification harness:** runs tests, probe, gate, and compare scripts.

## Journey inventory

| Journey | Goal | Surfaces | Verified |
|---|---|---|---|
| UJ-001 Route a goal and produce a plan | Goal + criteria → routed playbook + evidence contract | CLI/API | VERIFIED |
| UJ-002 Verify completion or block | Evidence + approval → PASS/BLOCK with reasons | CLI/API | VERIFIED |

## UJ-001 steps

| Step | Action / exact command | Expected | Observed evidence | Status |
|---|---|---|---|---|
| 1 | `uv run python -m pstack_poc catalog` | `CATALOG`; counts 24/22/60/2 | `docs/evidence.md` | VERIFIED |
| 2 | `uv run python -m pstack_poc plan --request data/examples/feature_plan.json` | `PLAN`; playbook `feature`; 2 criteria | `docs/evidence.md` | VERIFIED |
| 3 | Submit request with empty `done_criteria` | `CLARIFY`; exit `2` | `tests/test_cli.py`, `docs/evidence.md` | VERIFIED |
| 4 | Inspect `playbook.human_gate` for worktree cleanup | `required: true`; approval step present | S4, probe | VERIFIED |

## UJ-002 steps

| Step | Action / exact command | Expected | Observed evidence | Status |
|---|---|---|---|---|
| 1 | `uv run python -m pstack_poc verify --request data/examples/verified_completion.json` | `PASS`; exit `0` | `docs/evidence.md` | VERIFIED |
| 2 | `uv run python -m pstack_poc verify --request data/examples/unverified_completion.json` | `BLOCK`; exit `3`; missing evidence named | `docs/evidence.md` | VERIFIED |
| 3 | Submit gated completion with `human_approved: false` | `BLOCK`; `human_approval_missing` | S9, probe, `tests/test_verifier.py` | VERIFIED |
| 4 | Submit failing evidence (`exit_code: 1`) | `BLOCK`; criterion `failed` | S8, `tests/test_verifier.py` | VERIFIED |

## Journey coverage matrix

| Journey | Docs | Tests/probe | Entry point | Evidence |
|---|---|---|---|---|
| UJ-001 | `docs/user-journeys/UJ-001-route-and-plan.md` | S1–S5, S11, routing tests, probe | CLI `catalog`/`plan` | `docs/evidence.md` |
| UJ-002 | `docs/user-journeys/UJ-002-verify-and-block.md` | S6–S10, verifier tests, probe | CLI `verify` | `docs/evidence.md` |

Evidence-based friction found during implementation: trigger routing is sensitive to wording, so the POC exposes matched triggers and a manual override; evidence semantics require documentation because attestation is not execution. No user research was performed.

# Part IV — Verification Tooling Inventory

| Layer | Exists | Verified | Entry command | What it verifies |
|---|---|---|---|---|
| Offline tests | Yes | VERIFIED | `uv run pytest -q` | Unit behavior, 11 scenarios, negative controls |
| Target probe | Yes | VERIFIED | `uv run python scripts/probe_target.py` | Catalog integrity, all 22 routes, guards, PASS/BLOCK/gate, read-only |
| One-command gate | Yes | VERIFIED | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | Tests + probe + scenario suite + Markdown validation + exact marker |
| Scenario export | Yes | VERIFIED | `uv run python scripts/run_suite.py --export PATH` | 11 deterministic run rows |
| Regression prepare/compare | Yes | VERIFIED | `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py` | Faulted exit 1, reverted exit 0 |
| CLI demos | Yes | VERIFIED | `python -m pstack_poc ...` | JSON decisions and exit codes |
| CI workflow | Yes | VERIFIED | `.github/workflows/ci.yml` | Offline tests, probe, catalog, gate, regression exports, faulted/reverted compares; push run `52958587572` and manual-dispatch run `52959788758` passed all 11 steps each |
| CodeGraph CLI | Yes | VERIFIED | `codegraph status .` / `codegraph explore "<query>" -p .` | Local call graph, call paths, blast radius |
| GitNexus CLI | Attempted | NOT VERIFIED | `gitnexus analyze .` / `gitnexus impact run_target --direction upstream` | No index produced; analyze timed out |
| UI/browser E2E/Allure | No | NOT APPLICABLE | n/a | Level A scope |
| Video/GIF | No | NOT APPLICABLE | n/a | Level A scope |
| Model/judge evaluation | No | NOT APPLICABLE | n/a | Deterministic target |

Installed tool availability observed: Python 3.14.4, uv 0.11.7, pytest 9.2.0, Git, CodeGraph 1.6.4, GitNexus 1.6.12. CodeGraph produced a current local index and explore result; GitNexus did not complete analysis. OCR tooling was not installed. Hosted CI runs `52958587572` on `326aa14` and `52959788758` on `a336a4f` succeeded; no model runtime was invoked.

## Journey-to-tooling matrix

| Journey | Primary tooling | Coverage status |
|---|---|---|
| UJ-001 | pytest, probe, scenario S1–S5/S11, CLI plan | Covered and VERIFIED |
| UJ-002 | pytest, probe, scenario S6–S10, CLI verify, compare | Covered and VERIFIED |

## Prioritized gaps and verification recommendations

1. **Attestation trust:** add artifact hashing or command re-execution only if a future approved scope requires it; keep current deterministic gate unchanged.
2. **Hosted CI maintenance:** keep code-bearing pushes green on GitHub Actions; docs-only pushes are skipped by path filters, so use `workflow_dispatch` when a docs commit needs a run.
3. **GitNexus evidence:** diagnose the CLI timeout or run it in an environment where analysis completes before relying on impact/detect-changes/wiki outputs; currently **NOT VERIFIED**.
4. **Article card OCR:** optional; obtain OCR or manual transcription if card-level wording becomes a requirements source.
5. **Lexical routing coverage:** expand the route-probe set with real user phrasings and add tie/precision metrics if the catalog grows.
