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
- [x] Generated `results/final/` and `results/regression-demo/` ignored; 7 small evidence files committed under `results/sample/`.
- [x] Code-intelligence indexes ignored (`.codegraph-wsl/`, `.gitnexus/`) and generated/tool-vendored docs excluded narrowly from authored-Markdown validation.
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
- [x] CI workflow exposes offline tests, probe, gate, regression exports, faulted/reverted compares; push run `52958587572` on `326aa14` and manual-dispatch run `52959788758` on `a336a4f` both succeeded.
- [x] CodeGraph CLI evidence observed (37 files, 381 nodes, 955 edges); GitNexus analyze timeout and missing index marked `NOT VERIFIED`.
- [x] Source pack provenance recorded (commit `3c84260`, manifest digest `f716...`); installed skill symlinked to source pack (53 files, 6 prompts).
- [x] Repository pushed to `origin` (`jeff-gitcode/pstack-demo`); source pack pushed to `jeff-gitcode/codeflow-demo`; pack CI runs `52958559825` (`3528d5f`) and `52961175086` (`efd9266`) succeeded.
- [x] Claude marketplace and plugin manifests validated; installed skill symlink resolves to canonical 53-file pack with 6 prompts.
- [x] GitNexus analysis, CodeGraph MCP, and card OCR marked `NOT VERIFIED`.

## Documentation

- [x] Requirements, build contract, traces, plan/specs, architecture Parts I–IV.
- [x] README, runbook, journeys, acceptance criteria, test matrix, training 01–11, prompts.
- [x] Markdown links, tables, fences, and placeholders validated (38 files passed); generated `results/` and code-intelligence trees excluded.
- [x] Final tree rerun from the committed state; working tree clean and commit reported.
