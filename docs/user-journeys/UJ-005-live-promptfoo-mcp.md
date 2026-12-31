# UJ-005 — Local Live Model, Promptfoo, and MCP

- **Actor:** engineer checking the optional local model and tool-integration layers.
- **Goal:** exercise local Ollama review, Promptfoo eval, and the pstack MCP server without weakening deterministic gates.
- **Preconditions:** Ollama running on `127.0.0.1:11434` with `qwen2.5:7b`; Promptfoo `0.126.0` on PATH.

## Live model

```bash
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py
uv run pytest -m live evals/test_live.py -q
```

Observed: probe `7/7 checks passed`; workflow `passed` in 15.47s with plan-reviewer, evidence-auditor, and pass-auditor calls; deterministic decisions remained `PASS` / `BLOCK` / `BLOCK` / `PASS`; marker-live tests `2 passed in 23.92s`. Ollama reported `qwen2.5:7b` at 5.4 GB, `28%/72% CPU/GPU`, context 4096.

## Promptfoo

```bash
npm run promptfoo
```

Observed: 5/5 cases passed (100%), 0 failed/errors, 29s duration, 354 completion tokens, output `results/promptfoo/eval.json`, flags `--no-cache --no-share`, telemetry disabled, local provider only.

## MCP

```bash
uv run python scripts/probe_mcp.py
uv run pytest -q tests/test_mcp_server.py
```

Observed: MCP stdio probe `10/10 checks passed`; unit tests `5 passed`; tools `catalog`, `plan_task`, `verify_completion` return real target results. CodeGraph and GitNexus MCP configurations are installed for Claude Code/Codex/OpenCode; their CLIs are indexed and verified.

**Evidence:** `docs/live-model-probe.md`, `docs/promptfoo-eval.md`, `docs/local-agent-and-mcp.md`, `docs/evidence.md`.
