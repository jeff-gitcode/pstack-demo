# Acceptance Criteria — UJ-002 Verify and Block

All items were observed in the local environment unless marked otherwise.

- [x] Complete evidence with zero exit codes returns `PASS` and exit `0`.
- [x] Missing evidence for any criterion returns `BLOCK`, exit `3`, and names the criterion/reason.
- [x] Non-zero exit code returns `BLOCK` and marks the criterion `failed`.
- [x] Blank command/artifact or non-integer/boolean exit code returns `BLOCK` and marks the criterion `malformed`.
- [x] Any failing/malformed entry blocks even if another entry for the same criterion passes.
- [x] Required human gate without `human_approved: true` returns `BLOCK` with `human_approval_missing`.
- [x] Required human gate with `human_approved: true` returns `PASS` when evidence is complete.
- [x] `claimed_done: false` returns `BLOCK`.
- [x] Unrelated evidence is ignored and counted; it does not replace a missing criterion.
- [x] Criterion matching is case- and whitespace-insensitive.

**Evidence:** `docs/evidence.md`, `docs/gate-report.md`; tests `tests/test_verifier.py`, `tests/test_cli.py`; scenarios S6–S10; probe `scripts/probe_target.py`.
