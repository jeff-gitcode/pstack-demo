# UJ-001 — Route a Goal and Produce a Verification Contract

- **Actor:** developer or reviewer using the local CLI or Python API.
- **Goal:** turn a goal, done criteria, and constraints into a routed pstack playbook and an actionable evidence contract.
- **Preconditions:** repository synced with `uv sync --frozen`; catalog valid.
- **Related requirements:** FR-01, FR-02, FR-03, FR-04, FR-07.

## Main flow

| Step | Actor action / exact command | Expected result | Observed evidence | Status |
|---|---|---|---|---|
| 1 | `uv run python -m pstack_poc catalog` | `CATALOG`; 24 principles, 22 playbooks, 60 skills, 2 subagents | `docs/evidence.md` | VERIFIED |
| 2 | `uv run python -m pstack_poc plan --request data/examples/feature_plan.json` | `PLAN`; playbook `feature`; 5 principles; 5 skills; 2 evidence requirements | `docs/evidence.md` | VERIFIED |
| 3 | Inspect `playbook.matched_triggers`, `steps`, and `verification_contract` | Trigger provenance, ordered steps, one evidence requirement per criterion | `results/final/feature-plan.json` generated locally; schema in `docs/target-state-spec.md` | VERIFIED |
| 4 | Submit `{"goal":"Clean up disk and delete worktrees","done_criteria":["disk audit recorded"]}` | `PLAN`; `worktree-cleanup`; `human_gate.required: true`; approval step added | `tests/test_planner.py`, scenario S4, probe | VERIFIED |

## Alternative and failure paths

| Condition | Expected result | Verification |
|---|---|---|
| Empty done criteria | `CLARIFY`; exit `2`; reason names `done_criteria` | S5, `tests/test_cli.py`, probe |
| Unknown playbook override | `CLARIFY`; lists unknown override | `tests/test_routing.py`, probe |
| No trigger match | `CLARIFY`; asks for a workflow or override | `tests/test_routing.py` |
| Tied trigger score (`bug refactor`) | `CLARIFY`; names tied playbooks instead of guessing | `tests/test_routing.py` |

## Postconditions

- No files are modified and no external actions occur (`side_effects: []`).
- The returned plan can be submitted later with completion evidence.
