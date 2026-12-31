# 06 — Demo Scenarios

| ID | Demo | Input summary | Expected |
|---|---|---|---|
| S1 | Feature plan | CSV export goal + two criteria | `PLAN` / `feature` / no gate |
| S2 | Bug-fix plan | Scroll drift bug + repro criteria | `PLAN` / `bug-fix` |
| S3 | Investigation plan | Read-only question | `PLAN` / `investigation` |
| S4 | Human-gated cleanup plan | Worktree cleanup | `PLAN` / `worktree-cleanup` / gate required |
| S5 | Missing criteria guard | Refactor with empty criteria | `CLARIFY` |
| S6 | Complete evidence | Two criteria, two valid entries | `PASS` |
| S7 | Missing evidence | One valid entry only | `BLOCK` / `missing_evidence` |
| S8 | Failing evidence | Second entry has exit `1` | `BLOCK` / `failing_evidence` |
| S9 | Missing approval | Gated playbook, evidence valid | `BLOCK` / `human_approval_missing` |
| S10 | Approved gate | Gated playbook, `human_approved: true` | `PASS` |
| S11 | Catalog integrity | Catalog action | `CATALOG` / 24/22/60/2 |

Run all scenarios with `uv run python scripts/run_suite.py`. Scenario definitions are in [`evals/scenarios.py`](../evals/scenarios.py).
