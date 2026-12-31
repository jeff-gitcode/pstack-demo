# UJ-002 — Verify Completion or Block Unverified Work

- **Actor:** developer or reviewer submitting a completion packet.
- **Goal:** receive `PASS` only for complete observed evidence and required approval; otherwise receive specific `BLOCK` reasons.
- **Preconditions:** goal and done criteria supplied; completion object contains claimed state and evidence.
- **Related requirements:** FR-04, FR-05, FR-06, FR-07.

## Main flow — verified completion

| Step | Actor action / exact command | Expected result | Observed evidence | Status |
|---|---|---|---|---|
| 1 | `uv run python -m pstack_poc verify --request data/examples/verified_completion.json` | `PASS`; 2 criteria verified; exit `0` | `docs/evidence.md` | VERIFIED |
| 2 | Submit worktree cleanup with complete evidence and `human_approved: true` | `PASS`; gate satisfied | Scenario S10, `tests/test_verifier.py` | VERIFIED |

## Blocking paths

| Condition | Expected result | Verification |
|---|---|---|
| One criterion has no evidence | `BLOCK`; `missing_evidence` for that criterion; exit `3` | S7, `data/examples/unverified_completion.json`, probe |
| Evidence command has `exit_code: 1` | `BLOCK`; criterion `failed`; `failing_evidence` | S8, `tests/test_verifier.py` |
| Command or artifact is blank, or exit code is boolean/non-integer | `BLOCK`; criterion `malformed` | `tests/test_verifier.py` |
| Gated playbook lacks `human_approved: true` | `BLOCK`; `human_approval_missing` | S9, probe, `tests/test_verifier.py` |
| `claimed_done: false` | `BLOCK`; `completion_not_claimed` | `tests/test_verifier.py` |
| Evidence field is not a list or contains a non-object | `BLOCK`; malformed evidence gap | `tests/test_verifier.py` |
| One of several evidence entries for a criterion fails | `BLOCK`; criterion remains `failed` | `tests/test_verifier.py` |

## Postconditions

- `PASS` requires zero gaps and respects the human gate.
- `BLOCK` preserves per-criterion diagnostics for corrective action.
- The verifier never re-runs commands or modifies workspace state.
