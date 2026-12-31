# Acceptance Criteria — UJ-001 Route and Plan

All items were observed in the local environment unless marked otherwise.

- [x] Catalog reports exactly 24 principles, 22 playbooks, 60 skills, and 2 subagents and says `valid: true`.
- [x] Tampered counts, duplicate IDs, unknown playbook/skill/principle/subagent references, missing files, and invalid JSON are rejected by tests.
- [x] Feature request routes to `feature` and includes 5 principles, 5 skills, `poteto-agent`, and one evidence requirement per criterion.
- [x] Every one of the 22 playbooks routes from a unique probe goal; manual override works; unknown override, no match, and tie return `CLARIFY`.
- [x] Missing done criteria returns `CLARIFY` with exit `2`.
- [x] Human-gated playbooks (`shipping`, `autopilot-full`, `autopilot-stack`, `worktree-cleanup`) report `human_gate.required: true` and include an approval step.
- [x] Plan output has `side_effects: []` and `execution.external_calls: false`.

**Evidence:** `docs/evidence.md`, `docs/gate-report.md`; tests `tests/test_catalog.py`, `tests/test_routing.py`, `tests/test_planner.py`, `tests/test_cli.py`; probe `scripts/probe_target.py`.
