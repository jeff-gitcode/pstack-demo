# Acceptance Criteria — UJ-005 Live Model, Promptfoo, and MCP

- [x] Live mode uses only local `qwen2.5:7b` via `127.0.0.1:11434`.
- [x] Live plan review returns validated structured JSON with summary, risks, verification_focus, and boolean proceed.
- [x] Missing-evidence and human-gate cases remain deterministic `BLOCK`.
- [x] Live workflow exits 0 and records model, latency, and decisions in ignored `results/live/workflow-record.json`.
- [x] Marker-live tests are excluded from default pytest and pass with `-m live` (2 passed).
- [x] Promptfoo runs five cases against the local provider with `--no-cache --no-share`; 5 passed, 0 failed, 0 errors.
- [x] MCP stdio server handles initialize, tools/list, catalog, plan_task, verify_completion, and error responses.
- [x] MCP probe passes 10/10; offline MCP unit tests pass 5/5.
- [x] CodeGraph and GitNexus CLIs are indexed and their MCP configs are installed.
