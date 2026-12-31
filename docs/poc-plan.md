# POC Plan — pstack Workflow Gate

## Goal

Demonstrate the core operating contract described by the linked pstack article in a small local Python POC: given a goal, done criteria, and constraints, route to one of 22 pstack playbooks, compose principles/skills/subagents and an evidence contract, and refuse to mark work done unless every criterion is backed by observed evidence and required human approval.

## Scope

- In scope: catalog validation, deterministic routing, plan composition, completion verification, human-gate enforcement, CLI, offline tests, probe, one-command gate, regression compare, documentation, CI skeleton.
- Out of scope: LLM calls, executing plans/evidence commands, UI/E2E/report/video/GIF, hosted CI verification.

## Architecture sketch

```mermaid
flowchart LR
    REQ["Request JSON"] --> CLI["pstack_poc.cli"]
    CLI --> APP["app.run_target"]
    APP --> CAT["catalog.load_catalog"]
    APP --> ROUTE["routing.route_playbook"]
    APP --> PLAN["planner.build_plan"]
    APP --> VERIFY["verifier.verify_completion"]
    CAT --> DATA["data/pstack_catalog.json"]
    ROUTE --> DATA
    PLAN --> OUT["TargetOutput"]
    VERIFY --> OUT
    OUT --> EXPORT["evals/runner.py run export"]
    EXPORT --> COMPARE["compare_runs.py"]
```

## Milestones and exit gates

| Milestone | Deliverable | Exit gate |
|---|---|---|
| M0 Repository hygiene | Git baseline, `AGENTS.md`, `CLAUDE.md` | Baseline commit recorded |
| M1 Step 0 | Requirements, build contract, traceability | Scope and command manifest unambiguous |
| M2 Specifications | Plan, current/target specs, implementation prompt, framework notes | Every FR mapped to planned test |
| M3 Core + data | Catalog JSON, typed domain, planner/router/verifier, CLI, examples | `catalog` validates; demo plan/verify runs |
| M4 Tests + harness | Offline tests, scenarios, adapter, probe, gate, regression compare, CI skeleton | Offline tests and probe exit 0; gate marker exact; faulted/reverted compare exits 1/0 |
| M5 Documentation/evidence | README, system architecture, journeys/AC/test matrix, training docs, observed evidence | All required docs exist and validate; final tree rerun recorded |
| M6 Final verification | Fresh offline, probe, gate, regression, Markdown checks | Working tree clean; commit/push/hosted status reported honestly |

## Risk controls

- Routing collisions: score phrase matches, return `CLARIFY` on ties, and test every playbook with a unique probe.
- False "done": require per-criterion evidence with command, zero exit code, artifact; any invalid/failing evidence blocks.
- Side effects: app is pure read-only; no subprocess/network calls; `side_effects=[]`.
- Overclaiming: docs label evidence attestations as non-re-executed and hosted CI as `NOT VERIFIED`.

## Approved Level B and optional-layer add-on

After the Level A baseline was completed and published, the user approved adding:

- real local dashboard (`ui/app.py` + `ui/index.html`) with subprocess-backed APIs;
- Playwright E2E journeys + Allure directory/single-file reports + Trace Viewer verification;
- real narrated/subtitled walkthrough video/GIF with `--post-only` rebuild;
- local Ollama live review (advisory, deterministic gates preserved);
- Promptfoo local-provider eval with `--no-cache --no-share`;
- local stdio MCP server and probe;
- CodeGraph/GitNexus indexes, impact evidence, and GitNexus wiki.

Exit gates: default deterministic gate remains green; E2E 4/4 + Allure verified; video 16/16 + post-only; live probe/workflow/marker-live tests; Promptfoo 5/5; MCP 10/10 + unit tests; CodeGraph/GitNexus current; wiki retained and Markdown valid; hosted CI offline + e2e-allure observed after publication.
