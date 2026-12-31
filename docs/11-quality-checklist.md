# 11 — Quality Checklist

## Source and scope

- [x] Linked article fetched and access result recorded.
- [x] Upstream commit pinned; catalog counts 24/22/60/2 verified.
- [x] Inferences labeled `INFERRED`; card OCR gap marked `NOT VERIFIED`.
- [x] Level A, Level B UI/E2E/Allure, video/GIF, live model, Promptfoo, MCP, and GitNexus wiki recorded in build contract.
- [x] Cloud models/sharing/external sites remain out of scope.

## Repository hygiene

- [x] Git initialized; baseline and phase commits recorded.
- [x] `AGENTS.md` and `CLAUDE.md` exist.
- [x] No template pack or upstream clone copied into the POC root.
- [x] Generated results/reports/media/live/Promptfoo/MCP records, `node_modules/`, `.gitnexus/`, `.codegraph-wsl/` ignored.
- [x] Small inspectable evidence committed under `results/sample/`; GIF at `assets/user-journey.gif`.
- [x] No secrets, real PII, or credentials in committed files.

## Behavior and tests

- [x] Catalog rejects wrong counts, duplicates, unknown references, missing/invalid files.
- [x] All 22 playbooks route from unique probe goals.
- [x] Unknown override, unmatched goal, tied route, missing criteria clarify.
- [x] Plans are read-only with per-criterion evidence requirements.
- [x] `PASS` requires complete zero-exit evidence and required approval.
- [x] Missing, failing, malformed, mixed evidence block.
- [x] Human gates require explicit boolean `true`.
- [x] Three deterministic faults caught.
- [x] Dashboard APIs invoke real subprocesses; no mocked results.
- [x] Default `uv run pytest -q`: `171 passed, 2 deselected`.

## Level B and optional layers

- [x] E2E: 4 passed; 6 screenshots; 4 traces; 4 passed Allure results.
- [x] Allure directory + single-file (2,632,425 bytes) browser-verified; Trace Viewer opened.
- [x] Video: 90.84s, 1280×720, H.264/AAC, 12 captions, 16/16 checks, max volume -5.0 dB.
- [x] GIF: 3.8 MB, 1280×720, 4 fps, 22.75s, silent.
- [x] `--post-only` rebuild re-verifies.
- [x] Live probe 7/7; workflow passed 15.47s; marker-live tests 2 passed; gates preserved.
- [x] Promptfoo 5/5 local-provider cases; 0 failures/errors; 354 tokens.
- [x] MCP probe 10/10; unit tests 5 passed.
- [x] CodeGraph index 60/674/1561; GitNexus index 133/1136/1834.
- [x] GitNexus wiki status: `10 Markdown pages + HTML viewer generated (200.4s)`.

## Gate, hosted CI, docs

- [x] Default gate exits `0`; suite 11/11; exact marker.
- [x] Faulted compare exit `1`; reverted exit `0`.
- [x] Markdown validation 63 files passed.
- [x] Hosted CI: `run 52971062758 on code-bearing `cc89e12`: success (offline + e2e-allure)`.
- [x] README, runbook, journeys, acceptance criteria, test matrix, training 01–11, prompts, wiki, evidence/gate/verification.
- [x] Final tree rerun and clean commit reported.
