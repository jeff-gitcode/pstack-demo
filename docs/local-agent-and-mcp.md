# Local MCP and Code-Intelligence Integration

## Pstack MCP server

`src/pstack_poc/mcp_server.py` is a minimal local stdio JSON-RPC MCP server.

- **Entry:** `uv run python -m pstack_poc.mcp_server`
- **Protocol:** JSON-RPC 2.0 line-delimited over stdin/stdout; `initialize`, `notifications/initialized`, `ping`, `tools/list`, `tools/call`.
- **Tools:**
  - `catalog` — validates and returns the 24/22/60/2 catalog.
  - `plan_task` — invokes the real planner and returns a `TargetOutput`.
  - `verify_completion` — invokes the real deterministic completion gate.
- **Result shape:** MCP `content` text (JSON) plus `structuredContent` and `isError: false`.

### Probe and tests

```bash
uv run python scripts/probe_mcp.py
uv run pytest -q tests/test_mcp_server.py
```

Observed: probe `10/10 checks passed` (initialize, tools/list, catalog, plan, PASS/BLOCK verify, unknown-tool error); unit tests `5 passed`.

## CodeGraph and GitNexus enablement

- **CodeGraph 1.6.4:** MCP configuration installed/confirmed for Claude Code, Codex CLI, and opencode. Index command `codegraph index .` → **60 files, 674 nodes, 1,561 edges**, `Index is up to date`. `.codegraph-wsl/` is ignored.
- **GitNexus 1.6.12:** Linux-native install linked first on PATH; MCP setup configured for Claude Code, Codex, and opencode. `gitnexus analyze . --index-only` → **133 covered files, 1,136 nodes, 1,834 edges, 33 clusters, 46 flows**, up to date. GitNexus `impact run_target --direction upstream` returned `impactedCount: 3`, risk `LOW`, epistemic `exact`.
- **Root-cause fix:** earlier GitNexus failures came from a Windows-installed package executed under WSL (`lbugjs.node: invalid ELF header`). Linux-native GitNexus is now first on PATH at `~/.local/bin/gitnexus`.

## Limits

- MCP server is local stdio only; no HTTP transport/auth was added.
- GitNexus MCP configuration is installed; query verification was performed through the GitNexus CLI and CodeGraph CLI.
- A model-driven local agent loop is not separately implemented; live Ollama review is covered by `scripts/probe_live_model.py` and `scripts/run_live_workflow.py`.
