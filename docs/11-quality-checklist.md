# 11 — Quality Checklist

## Source and scope

- [x] Linked article fetched and access result recorded.
- [x] Supporting upstream commit pinned and catalog counts observed.
- [x] Inferences labeled `INFERRED`; card OCR gap marked `NOT VERIFIED`.
- [x] Level A scope recorded; UI/E2E/video/live layers marked not applicable.

## Repository hygiene

- [x] Git initialized with baseline commit.
- [x] `AGENTS.md` and `CLAUDE.md` exist.
- [x] No template pack or upstream clone copied into the POC root.
- [x] Generated `results/` ignored except `.gitkeep`.
- [x] No secrets, real PII, or private URLs in committed files.

## Behavior and tests

- [x] Catalog rejects wrong counts, duplicates, unknown references, missing/invalid files.
- [x] All 22 playbooks route from unique probe goals.
- [x] Unknown override, unmatched goal, tied route, and missing criteria clarify.
- [x] Plans are read-only and include per-criterion evidence requirements.
- [x] `PASS` requires complete zero-exit evidence and required approval.
- [x] Missing, failing, malformed, and mixed evidence block.
- [x] Human gate requires explicit boolean `true`.
- [x] Three faults are caught by intended scenarios/negative controls.

## Gate and evidence

- [x] `uv run pytest -q` passes (152).
- [x] Probe passes (`32/32`).
- [x] Gate exits `0` with exact final marker and `11/11` suite.
- [x] Faulted compare exits `1`; reverted compare exits `0`.
- [x] Observed commands, exits, counts, and artifact paths recorded in evidence/gate/verification docs.
- [x] Hosted CI, remote push, and card OCR marked `NOT VERIFIED`.

## Documentation

- [x] Requirements, build contract, traces, plan/specs, architecture Parts I–IV.
- [x] README, runbook, journeys, acceptance criteria, test matrix, training 01–11, prompts.
- [x] Markdown links, tables, fences, and placeholders validated.
- [x] Final tree rerun from the committed state; working tree clean and commit reported.
