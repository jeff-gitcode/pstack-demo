# System Architecture — pstack Workflow Gate POC

- **Document date:** 2026-12-31
- **Specification URL:** https://mp.weixin.qq.com/s/wTnBP4J319d_IcePF8A0Wg
- **Specification title:** 24 条原则、22 套流程 pstack 入门指南 (`薛定谔爱编程`)
- **Supporting source:** https://github.com/backnotprop/pstack @ `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44` (mirror of `cursor/plugins/pstack`)
- **Local repository:** `/mnt/d/dev/pstack-demo` (`origin`: https://github.com/jeff-gitcode/pstack-demo); architecture refreshed through the Level B and optional-layer change set
- **Scope:** Parts I–IV (system architecture, detailed design, user journeys, verification tooling)
- **Method:** `jeff-explore-code-skill` checklist plus `prompts/generate-system-architecture.md`. Evidence combined CodeGraph CLI `1.6.4`, GitNexus CLI `1.6.12` (Linux-native), targeted static reads, pinned upstream docs, Git history, and observed command outputs. GitNexus impact and wiki are verified; interactive agent MCP sessions remain **NOT VERIFIED**.

## Evidence availability

| Evidence source | Availability | Notes |
|---|---|---|
| Linked article | VERIFIED (text metadata + headings) | Default fetch hit WeChat environment verification; mobile WeChat UA returned HTTP 200 with title, author, summary metadata, and the six-card list. Cards are images and OCR was not run. |
| Upstream catalog | VERIFIED | Shallow clone at `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`; counts 24/22/60/2 observed with `find`/`wc`. |
| Repository source | VERIFIED | Direct reads and line-numbered excerpts of `src/`, `evals/`, `scripts/`, `tests/`. |
| Git history | VERIFIED | Commits from baseline through the Level B/optional change set; `origin/main` pushed; prior hosted runs verified; current integrated hosted run: `run 52971062758 on code-bearing cc89e12: success (offline + e2e-allure)`; no PR metadata. |
| Generator pack | VERIFIED | `codeflow-demo` source-pack head `efd9266` (bundle assets from `3c84260`; validation baseline `3528d5f`); pack hosted CI runs `52958559825` and `52961175086` succeeded; `sync_plugin_template.py --check` → 45 template files + 6 prompts, digest `f716dd202cd8`; installed skill symlink resolves to the canonical 53-file pack. |
| Runtime evidence | VERIFIED | Offline tests (171 passed, 2 deselected), probe 32/32, gate, regression, E2E 4/4, Allure verification, video 16/16, live workflow, Promptfoo 5/5, MCP 10/10, CodeGraph/GitNexus indexes observed. |
| Code intelligence | VERIFIED | CodeGraph 1.6.4: 60 files, 674 nodes, 1,561 edges. GitNexus 1.6.12: 133 covered files, 1,136 nodes, 1,834 edges, 33 clusters, 46 flows; impact LOW/3; wiki status `10 Markdown pages + HTML viewer generated (200.4s)`. |
| Article card body text | NOT VERIFIED | Six detail cards are images; OCR tools were absent. Headline counts and concepts were corroborated through upstream source. |

### CodeGraph and GitNexus evidence

- **CodeGraph 1.6.4:** `codegraph index .` → **60 files, 674 nodes, 1,561 edges**, `Index is up to date` (`results/sample/codegraph-status.txt`). Node kinds include 235 functions, 218 imports, 17 classes; language coverage 48 Python, 6 JavaScript, 3 YAML, 2 TypeScript files. `.codegraph-wsl/` is chosen on the Windows drive and ignored.
- **GitNexus 1.6.12:** Windows-installed GitNexus under WSL failed with `lbugjs.node: invalid ELF header`, causing analyze hangs. Linking Linux-native `~/.local/bin/gitnexus` to `~/.local/npm-global/bin/gitnexus` fixed it. `gitnexus analyze . --index-only` → **133 covered files, 1,136 nodes, 1,834 edges, 33 clusters, 46 flows**; `gitnexus status` → up-to-date at the integrated code commit (133 covered files); `gitnexus impact run_target --direction upstream` → `impactedCount: 3`, risk `LOW`, epistemic `exact`.
- **GitNexus wiki:** generated from the graph with local Ollama `qwen2.5:7b` (OpenAI-compatible loopback endpoint); status: `10 Markdown pages + HTML viewer generated (200.4s)`; retained at `docs/wiki/` after link/placeholder normalization.
- **MCP configuration:** CodeGraph and GitNexus entries are present in Claude Code and Codex configs; GitNexus is also configured in opencode. CLI paths are verified; interactive agent MCP client sessions are **NOT VERIFIED**.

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
| CodeGraph CLI | 60 files, 674 nodes, 1,561 edges; index current | `results/sample/codegraph-status.txt`, `docs/evidence.md` |
| GitNexus CLI | 133 covered files, 1,136 nodes, 1,834 edges, 33 clusters, 46 flows; impact LOW/3 | `results/sample/gitnexus-status.txt`, `gitnexus-impact.json` |
| GitNexus wiki | `10 Markdown pages + HTML viewer generated (200.4s)` | `docs/wiki/` |
| UI backend | health/catalog/plan/verify/regression endpoints pass; real subprocesses | `tests/test_ui.py` |
| Playwright E2E + Allure | 4 passed; 6 screenshots; 4 traces; reports + Trace Viewer verified | `docs/evidence.md`, `docs/user-journey-e2e-plan.md` |
| Video/GIF | 90.84s H.264/AAC; 12 captions; 16/16 checks; GIF 3.8 MB; post-only pass | `docs/video-evidence.md` |
| Live model | probe 7/7; workflow passed 15.47s; marker-live tests 2 passed | `docs/live-model-probe.md` |
| Promptfoo | 5/5 passed; 0 failed/errors; local provider | `docs/promptfoo-eval.md` |
| MCP server | probe 10/10; unit tests 5 passed | `docs/local-agent-and-mcp.md` |
| Sample evidence retention | 7 files, 54,665 bytes committed under `results/sample/` | `docs/evidence.md`, `docs/verification.md` |
| Hosted CI | Prior offline-only runs succeeded; integrated `offline` + `e2e-allure` run on `cc89e12` succeeded | [run 52971062758](https://github.com/jeff-gitcode/pstack-demo/actions/runs/52971062758) |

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
| Interactive MCP client session | Config files installed for Claude/Codex/opencode; CLIs verified | Client-side MCP handshake is **NOT VERIFIED**; pstack MCP stdio server itself is probed 10/10. |
| Hosted CI on docs-only commits | Push run `52958587572` verified on `326aa14`; manual-dispatch run `52959788758` verified on `a336a4f` | Docs-only pushes are excluded by path filters; use `workflow_dispatch` if CI must run on a docs commit. |
| UI/E2E/video/live layer | Out of Level A scope | **NOT APPLICABLE** for this build. |

## Required-evidence checklist

- [x] Entry points and call chains traced from actual source.
- [x] Dependencies and runtime topology identified from manifest/source.
- [x] Tests, probe, gate, CLI, and regression outcomes observed and recorded.
- [x] Git history and remote/hosted limitations stated.
- [x] CodeGraph/GitNexus indexes, impact, and wiki recorded; MCP client-session limit marked **NOT VERIFIED**.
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
| CodeGraph CLI | Yes | VERIFIED | `codegraph index .` / `codegraph status .` / `codegraph explore ...` | 60 files, 674 nodes, 1,561 edges |
| GitNexus CLI | Yes | VERIFIED | `gitnexus analyze . --index-only` / `status` / `impact` | 133 covered files, 1,136 nodes, 1,834 edges, 33 clusters, 46 flows |
| GitNexus wiki | Yes | `VERIFIED` | `gitnexus wiki ... --provider openai --model qwen2.5:7b --base-url http://127.0.0.1:11434/v1` | `docs/wiki/` |
| Dashboard | Yes | VERIFIED | `uv run python ui/app.py`; `pytest tests/test_ui.py` | health, catalog, plan, verify, regression subprocess APIs |
| Playwright E2E + Allure | Yes | VERIFIED | `npm run e2e`; `npm run allure`; `npm run verify:allure` | 4 browser journeys, reports, traces, Trace Viewer |
| Video/GIF | Yes | VERIFIED | `scripts/journey_video.py`; `verify_video.py`; `--post-only` | 90.84s video, captions, GIF, 16/16 checks |
| Live model | Yes | VERIFIED | `probe_live_model.py`; `run_live_workflow.py`; `pytest -m live` | local qwen2.5:7b, gates preserved |
| Promptfoo | Yes | VERIFIED | `npm run promptfoo` | 5/5 local-provider cases |
| Local MCP server | Yes | VERIFIED | `probe_mcp.py`; `pytest tests/test_mcp_server.py` | JSON-RPC MCP tools |
| UI/browser E2E/Allure | No | NOT APPLICABLE | n/a | Level A scope |
| Video/GIF | No | NOT APPLICABLE | n/a | Level A scope |
| Model/judge evaluation | No | NOT APPLICABLE | n/a | Deterministic target |

Installed tool availability observed: Python 3.14.4, uv 0.11.7, pytest 9.2.0, Node 24.22.3, npm 11.19.1, Playwright 1.66.1, Java 21.0.13.1, ffmpeg/ffprobe 8.0.1, edge-tts 7.4.2, Ollama 0.21.0 with qwen2.5:7b, Promptfoo 0.126.0, CodeGraph 1.6.4, GitNexus 1.6.12. All CLI paths were verified locally; OCR tooling was not installed.

## Journey-to-tooling matrix

| Journey | Primary tooling | Coverage status |
|---|---|---|
| UJ-001 | pytest, probe, scenario S1–S5/S11, CLI plan | Covered and VERIFIED |
| UJ-002 | pytest, probe, scenario S6–S10, CLI verify, compare | Covered and VERIFIED |

## Prioritized gaps and verification recommendations

1. **Attestation trust:** add artifact hashing or command re-execution only if a future approved scope requires it; keep current deterministic gate unchanged.
2. **Hosted CI maintenance:** keep code-bearing pushes green on GitHub Actions (offline + e2e-allure); docs-only pushes are skipped by path filters, so use `workflow_dispatch` when a docs commit needs a run.
3. **Interactive MCP client session:** verify the installed CodeGraph/GitNexus MCP entries in a live Claude/Codex/opencode session; currently only config presence and CLIs are verified.
4. **Promptfoo semantic calibration:** current assertions are structural; add calibrated semantic checks only if plan-review quality scoring is required.
4. **Article card OCR:** optional; obtain OCR or manual transcription if card-level wording becomes a requirements source.
5. **Lexical routing coverage:** expand the route-probe set with real user phrasings and add tie/precision metrics if the catalog grows.


# Part V — Level B and Optional-Layer Architecture

## Extended component diagram

```mermaid
flowchart LR
    UI["ui/app.py: ThreadingHTTPServer"] --> SUB["subprocess: python -m pstack_poc / scripts"]
    SUB --> APP["pstack_poc.app:run_target"]
    HTML["ui/index.html JS"] --> UI
    E2E["tests/e2e/dashboard.spec.ts"] --> UI
    E2E --> ALL["JOURNEY_ALLURE_DIR Allure results"]
    ALL --> AGG["scripts/generate_allure_report.mjs"]
    AGG --> VER["scripts/verify_allure_report.mjs"]
    REC["scripts/record_video_chapters.mjs"] --> UI
    REC --> ALLFILE["results/allure-single.html"]
    VID["scripts/journey_video.py"] --> REC
    VID --> TTS["edge-tts"]
    VID --> FF["ffmpeg / ffprobe"]
    LIVE["pstack_poc.live"] --> APP
    LIVE --> OLL["Ollama 127.0.0.1:11434 qwen2.5:7b"]
    PF["evals/promptfoo/provider.mjs"] --> OLL
    MCP["pstack_poc.mcp_server"] --> APP
    CG["CodeGraph .codegraph-wsl"] --> APP
    GN["GitNexus .gitnexus + docs/wiki"] --> APP
```

## New module inventory

| Path/module | Responsibility | Evidence |
|---|---|---|
| `ui/app.py` | HTTP server, static UI, JSON APIs invoking real subprocesses | `DashboardHandler`, `run_python`, `run_cli_with_request`, `run_regression`, `make_server` |
| `ui/index.html` | Four-tab dashboard with real controls and outputs | `tab-catalog`, `tab-plan`, `tab-verify`, `tab-regression`; E2E selectors |
| `src/pstack_poc/live.py` | Ollama configuration, JSON generation, plan/evidence review validation | `live_config`, `list_local_models`, `live_review_plan`, `live_audit_completion` |
| `src/pstack_poc/mcp_server.py` | Local stdio JSON-RPC MCP server | `TOOLS`, `handle_message`, `main` |
| `playwright.e2e.config.ts` | Dedicated port, real UI webServer, trace/screenshot, Allure reporter | `PSTACK_UI_PORT`, `JOURNEY_ALLURE_DIR` |
| `tests/e2e/dashboard.spec.ts` | Four real browser journeys | UJ-E2E-01..04 |
| `scripts/generate_allure_report.mjs` | Directory + inlined single-file Allure report | `allure-commandline`, asset inlining |
| `scripts/verify_allure_report.mjs` | Browser verification of `file://`, HTTP report, trace archives, Trace Viewer | verification summary + PNGs |
| `scripts/record_video_chapters.mjs` | Per-chapter Playwright `recordVideo` driving real UI/Allure | 5 raw WebM clips + frames |
| `scripts/journey_video.py` | TTS, timeline, normalization, concat, subtitle burn, GIF, `--post-only` | `manifest.json`, `video.mp4`, `captions.*`, `assets/user-journey.gif` |
| `scripts/verify_video.py` | ffprobe/ffmpeg/frame/audio/GIF checks | `verification.json` (16 checks) |
| `scripts/probe_live_model.py`, `scripts/run_live_workflow.py`, `evals/test_live.py` | Optional Ollama probe, full workflow, marker-live tests | `results/live/*`, live tests |
| `evals/promptfoo/provider.mjs`, `promptfooconfig.yaml`, `tests.yaml`, `scripts/run_promptfoo_eval.mjs` | Local Promptfoo provider, 5 cases, no-cache/no-share runner | `results/promptfoo/eval.json` |
| `scripts/probe_mcp.py`, `tests/test_mcp_server.py` | MCP protocol probe + offline unit tests | `results/mcp/probe.json` |

## Extended entry points and call chains

1. **Dashboard browse:** `GET /` → static HTML; browser JS calls `/health` then `/api/catalog`, `/api/probe`, `/api/plan`, `/api/verify`, or `/api/regression`. Each API opens a real subprocess with cwd repo root and parses JSON.
2. **Plan/verify API:** request JSON → temporary `results/ui-requests/*.json` → `python -m pstack_poc plan|verify --request <file>` → stdout JSON parsed to `output` → response `{ok, exit_code, duration_ms, command, stdout, stderr, output}`.
3. **E2E:** Playwright `webServer` starts `uv run python ui/app.py` on `PSTACK_UI_PORT`; each test creates a fresh context, drives UI controls, attaches screenshots; Allure reporter stores results/traces in `JOURNEY_ALLURE_DIR`.
4. **Allure verification:** generate directory report + inline single-file → open `file://` and HTTP → validate 4 passed results, screenshots/traces, ZIP `trace.trace` → launch `playwright show-trace` on a free loopback port → open real Trace Viewer → save verification screenshots.
5. **Video:** create TTS audio per chapter → compute durations → write manifest → start dashboard → record each chapter in Chromium → normalize to H.264/AAC → concat → burn SRT/VTT → create 4 fps GIF → verify. `--post-only` skips TTS/recording.
6. **Live:** deterministic plan → Ollama plan review (advisory) → deterministic BLOCK on missing evidence → Ollama evidence audit → deterministic human-gate BLOCK → deterministic PASS → Ollama pass audit.
7. **MCP:** stdin JSON-RPC line → `handle_message` → `run_target` → JSON-RPC result with JSON text + structured content.
8. **Code intelligence:** CodeGraph indexes Python/JS/TS/YAML; GitNexus analyzes Python graph with clusters/processes; wiki generated by local LLM from graph.

## Extended configuration and data contracts

| Option/artifact | Contract |
|---|---|
| `PSTACK_UI_PORT` | default 8765; validated integer 1–65535; used by dashboard and Playwright webServer |
| `JOURNEY_ALLURE_DIR` | default `results/allure-results`; used by Playwright reporter, Allure generation and verification |
| `PSTACK_OLLAMA_URL` | default `http://127.0.0.1:11434`; trailing slash trimmed |
| `PSTACK_LIVE_MODEL` | default `qwen2.5:7b`; passed to `/api/generate` and Promptfoo local provider |
| Allure summary | `results/allure-verification/summary.json`: results, passed, screenshots, traces, singleFile, directoryReport, traceViewerOpened, traceViewerScreenshot |
| Video manifest | voice, post_only, chapters (id/title/text/audio/audio_duration/duration/duration_ms), outputs (video/captions/gif), status |
| Video verification | passed, checks, video metadata, captions, sampled frames, GIF metadata, post_only_manifest |
| MCP tools | `catalog`, `plan_task`, `verify_completion`; content JSON + structuredContent + isError |
| Live records | `results/live/probe.json`, `workflow-record.json` (ignored; summary copied to `results/sample/`) |

## Extended verification evidence

- **Default gate stays isolated:** `evals/test_live.py` is marker-live and excluded by `addopts`; Playwright TS tests are outside pytest discovery. Default run: `171 passed, 2 deselected`.
- **E2E/Allure:** 4 passed, 6 journey screenshots, 4 traces, 10 screenshot attachments in Allure; single-file 2,632,425 bytes; reports + Trace Viewer browser-verified.
- **Video/GIF:** 90.84s MP4, 12 captions, 16/16 checks, GIF 3.8 MB, `--post-only` verified.
- **Live/Promptfoo/MCP:** live probe 7/7; workflow pass 15.47s; live tests 2 passed; Promptfoo 5/5 with 354 tokens; MCP probe 10/10 + 5 unit tests.
- **Graph/wiki:** CodeGraph 60/674/1561; GitNexus 133/1136/1834; wiki `10 Markdown pages + HTML viewer generated (200.4s)`.
- **Hosted CI:** `run 52971062758 on code-bearing cc89e12: success (offline + e2e-allure)`.

## Extended risks and limits

| Item | Status / mitigation |
|---|---|
| Browser/Allure CI requires Java, Node, Chromium | CI installs Temurin Java 21, npm lockfile, Playwright Chromium; local setup recorded in runtime probe |
| Video/TTS relies on edge-tts network | TTS succeeded locally; hosted media execution not claimed |
| Live model is slow (seconds per call) | Advisory only; 15.47s full workflow; local GPU/CPU observed; marker-live excluded from default gate |
| Local Ollama model variance | Strict JSON schema + deterministic gate authority; temperature 0/seed 42 for repeatability |
| Promptfoo structural-only assertions | Clearly documented as structural plan-review checks, not semantic quality calibration |
| MCP client session | pstack server probed; CodeGraph/GitNexus configs installed; interactive agent client session not verified |
| GitNexus wiki generated by local LLM | Model-generated docs; cite as generated; links/placeholders normalized before authored-Markdown validation |

## Updated required-evidence checklist

- [x] Level B UI/E2E/Allure verified with real browser output and reports.
- [x] Video/GIF verified with ffprobe/ffmpeg/frame checks and post-only rebuild.
- [x] Live model/Promptfoo/MCP local layers verified with deterministic guardrails intact.
- [x] CodeGraph/GitNexus indexes, impact, and wiki evidence recorded; MCP client-session limitation marked.
- [x] Hosted CI and final remote state recorded from observed commands only.
