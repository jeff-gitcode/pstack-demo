# Implementation Prompt

Build the local-only `pstack_poc` Python package in this repository from the Step 0 contract.

1. Create `data/pstack_catalog.json` with provenance to the article and upstream commit `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`, 24 principle entries, 22 playbook entries, 60 skill names, and 2 subagents. Every playbook must declare triggers, skills, principles, subagent, checkpoints, and human-gate status.
2. Implement typed config, catalog loading/validation, routing, planning, completion verification, fault injection, regression compare, and CLI using Python standard library only.
3. Add 11 deterministic scenarios and adapter/checks/runner seams. Add offline unit tests covering config, catalog integrity, all 22 routes, plan composition, read-only behavior, verification pass/block cases, human gates, CLI, faults, compare, and run export.
4. Add `scripts/probe_target.py`, `scripts/run_evals.sh`, `scripts/run_suite.py`, `scripts/prepare_regression_demo.py`, and `scripts/compare_runs.py`; gate must end with exact marker `== all demo gates passed ==`.
5. Add CI skeleton with offline tests + probe; do not claim hosted execution.
6. Write README, system architecture, journey/acceptance/test-matrix docs, 11 training docs, evidence/gate/verification docs, and reusable prompts. Only report observed results; mark unrun/hosted items `NOT VERIFIED`.
7. Run final verification from the final tree and commit cleanly.
