# 03 — Architecture

```mermaid
flowchart LR
    CLI["pstack_poc.cli:main"] --> APP["pstack_poc.app:run_target"]
    APP --> CAT["catalog.load_catalog"]
    APP --> ROUTE["routing.route_playbook"]
    APP --> PLAN["planner.build_plan"]
    APP --> VER["verifier.verify_completion"]
    PLAN --> ROUTE
    VER --> PLAN
    CAT --> JSON["data/pstack_catalog.json"]
    RUNNER["evals.runner:run_suite"] --> ADAPTER["evals.adapter:make_case_for"]
    ADAPTER --> APP
    RUNNER --> EXPORT["results/**/run_export.json"]
    COMPARE["pstack_poc.compare"] --> EXPORT
```

- `catalog.py` parses and validates the local JSON at the boundary.
- `routing.py` scores trigger phrases, honors valid overrides, and clarifies unmatched/tied routes.
- `planner.py` composes a read-only plan and evidence contract.
- `verifier.py` applies fail-closed evidence and human-gate checks.
- `app.py` dispatches `CATALOG`, `PLAN`, `VERIFY`, and faults.
- `evals/` and `scripts/` provide the deterministic gate and regression comparison.

Full source-cited design: [`docs/system-architecture.md`](system-architecture.md).
