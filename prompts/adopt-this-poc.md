# Reusable Prompt — Adopt this pstack Workflow Gate POC

Use this prompt to adapt the repository to another workflow catalog while preserving the deterministic Level A gate.

```text
You are adapting the local pstack Workflow Gate POC.

READ FIRST
- docs/input-requirements.md
- docs/build-contract.md
- docs/target-state-spec.md
- docs/system-architecture.md
- README.md

INPUTS TO REPLACE
- New catalog source: <URL_OR_PATH>
- New catalog file: data/pstack_catalog.json
- New route probe goals: data/route_probes.json
- New scenarios: evals/scenarios.py
- Evidence scope: <gate only | additional approved layers>
- Local-only policy: <constraints>

STEPS
1. Read the new source and record provenance, retrieval date, counts, and NOT VERIFIED gaps in docs/input-requirements.md.
2. Update data/pstack_catalog.json and EXPECTED_COUNTS together. Add tests that reject wrong counts, duplicates, unknown references, and malformed fields.
3. Replace routing triggers and route probes. Keep unknown-override, unmatched, and tied-route clarification behavior.
4. Update plan composition metadata: checkpoints, principles, skills, subagent, and human-gate flags. Document inferred gates explicitly.
5. Preserve the completion gate invariant: PASS only when every done criterion has complete zero-exit evidence and required approvals; any failing or malformed evidence blocks.
6. Update scenarios and tests. Do not leave sample pstack domain strings behind unless the pstack catalog is intentionally retained.
7. Run uv run pytest -q, uv run python scripts/probe_target.py, and RESULTS_DIR=results/final bash scripts/run_evals.sh. Require the exact final marker == all demo gates passed ==.
8. Run scripts/prepare_regression_demo.py and compare baseline against faulted (exit 1) and reverted (exit 0).
9. Refresh README, docs/evidence.md, docs/gate-report.md, docs/verification.md, and docs/system-architecture.md using observed results only.
10. Commit cleanly and report commit hash, remote/push state, hosted CI status, and unverified items honestly.
```
