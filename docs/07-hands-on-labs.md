# 07 — Hands-On Labs

## Lab 1 — Trace a request end to end

1. Run `uv run python -m pstack_poc plan --request data/examples/feature_plan.json`.
2. Identify `playbook.matched_triggers`, `principles`, `skills`, and `steps`.
3. Confirm `verification_contract.criteria` has one item per done criterion and `side_effects` is `[]`.

## Lab 2 — Prove the completion gate blocks

1. Run `uv run python -m pstack_poc verify --request data/examples/unverified_completion.json` and note exit `3`.
2. Copy the JSON to `/tmp`, add the missing second evidence entry with `exit_code: 0`, and rerun `verify --request /tmp/....json`.
3. Observe `PASS`. Then change that exit code to `1` and observe `BLOCK` / `failing_evidence`.

## Lab 3 — Exercise a human gate

1. Plan `"Clean up disk and delete worktrees"` with one criterion.
2. Submit complete evidence with `human_approved: false`; observe `BLOCK`.
3. Set `human_approved: true`; observe `PASS`.

## Lab 4 — Trigger clarification

1. Submit empty `done_criteria`; observe `CLARIFY`, exit `2`.
2. Submit `"bug refactor"`; observe tie clarification.
3. Add `"playbook": "refactor"` is invalid; use `"refactoring"` and observe `PLAN`.

## Lab 5 — Inspect regression detection

1. Run `uv run python scripts/prepare_regression_demo.py`.
2. Compare baseline to faulted and confirm exit `1`.
3. Compare baseline to reverted and confirm exit `0`.
