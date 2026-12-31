# Claude Repository Notes

Read `AGENTS.md` first. This is a deterministic pstack workflow gate POC with optional Level B (UI + Playwright + Allure), video/GIF, local Ollama live review, Promptfoo, MCP, and GitNexus/CodeGraph layers.

- Default gate stays model-free: browser, live-model, Promptfoo, MCP, and media commands are separate entry points.
- Preserve fail-closed evidence/human-gate invariants and the 24/22/60/2 catalog contract.
- Keep generated outputs ignored; commit only `results/sample/` small evidence and `assets/user-journey.gif`.
- Use Linux-native `gitnexus` and `codegraph`; reindex after code changes and refresh `docs/wiki/` link hygiene.
- Re-run default tests/probe/gate, Markdown validation, and any layer affected by a change. Record only observed results; mark unexecuted/hosted-only items `NOT VERIFIED`.
