# 09 — Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `ERROR: Unsupported mode 'live'` | `PSTACK_MODE` is not `deterministic` | `export PSTACK_MODE=deterministic` |
| `cannot read catalog...` | Bad `PSTACK_CATALOG` path | Point to `data/pstack_catalog.json` or unset the variable |
| `actual counts ... do not match` | Catalog edited without updating all entries | Restore exact 24/22/60/2 data or update counts and references together |
| `unknown playbook '...'` | Invalid manual override | Use an ID from `uv run python -m pstack_poc catalog` or the catalog JSON |
| `no playbook matched` | Goal lacks trigger language | Name the workflow explicitly or add a valid `playbook` override |
| `ambiguous playbook match` | Two playbooks tie | Set the `playbook` override to the intended ID |
| `CLARIFY: completion object is required` | `verify` used without `completion` | Add `completion` or use `plan` |
| `BLOCK ... missing_evidence` | No evidence entry matches a criterion | Add an entry with the exact criterion text |
| `BLOCK ... malformed_evidence` | Blank command/artifact or non-integer exit code | Provide non-empty strings and integer `0` |
| `BLOCK ... human_approval_missing` | Gated playbook lacks approval | Set boolean `human_approved: true` only after real approval |
| Compare returns `2` / argparse error | Missing export path | Run `prepare_regression_demo.py` first |
| `uv sync --frozen` fails | Lockfile/package mismatch | Restore committed lockfile; do not silently relock |

Known boundary: the verifier does not execute commands or authenticate artifacts. `PASS` means the structured attestation is complete, not that the commands were re-run.
