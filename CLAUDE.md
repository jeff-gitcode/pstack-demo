# Claude Repository Notes

Read `AGENTS.md` first. This repository is a deterministic, local-only POC for pstack-style workflow routing and verification. Use `uv run ...` for all Python commands. Do not add UI, browser E2E, video, hosted CI claims, model judges, or cloud dependencies unless the build contract is updated first. The final gate marker must remain exactly `== all demo gates passed ==`.

- Preserve the fail-closed evidence/human-gate invariants and the 24/22/60/2 catalog contract.
- Commit small evidence only under `results/sample/`; keep generated outputs and code-intelligence indexes ignored.
- Use CodeGraph for call-path refresh; record GitNexus CLI attempts and `NOT VERIFIED` status honestly.
- Re-run tests, probe, gate, regression compares, and Markdown validation after any change and update evidence with observed results only.
- Hosted CI push run `52958587572` on `326aa14` and manual-dispatch run `52959788758` on `a336a4f` are verified. Documentation-only commits do not auto-trigger CI; use `workflow_dispatch` if a run is needed on a docs commit.
