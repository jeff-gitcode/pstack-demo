# 05 — User Guide

## Catalog

```bash
uv run python -m pstack_poc catalog
```

Validates counts, uniqueness, cross-references, and provenance. Exit `0` on success; `1` on catalog/config errors.

## Plan

```bash
uv run python -m pstack_poc plan --request data/examples/feature_plan.json
```

The request requires `goal` and `done_criteria`; `constraints` and `playbook` override are optional. Decisions:

- `PLAN` (exit `0`): routed playbook + evidence contract.
- `CLARIFY` (exit `2`): missing/invalid input, unknown override, no match, or tie.

## Verify

```bash
uv run python -m pstack_poc verify --request data/examples/verified_completion.json
uv run python -m pstack_poc verify --request data/examples/unverified_completion.json
```

Verification requires a `completion` object:

```json
{
  "claimed_done": true,
  "human_approved": false,
  "evidence": [
    {"criterion": "offline tests pass", "command": "uv run pytest -q", "exit_code": 0, "artifact": "results/final/run_export.json"}
  ]
}
```

- `PASS` (exit `0`): every done criterion has valid zero-exit evidence; required gate approved.
- `BLOCK` (exit `3`): reasons are listed per criterion.

`run --request PATH` auto-dispatches by `action`, or by presence of `completion` when `action` is absent.
