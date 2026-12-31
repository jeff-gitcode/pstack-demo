# 10 — FAQ

**Is this an LLM application?** The default gate is deterministic and model-free. Optional local Ollama adds advisory plan/evidence review without changing PASS/BLOCK logic.

**What is Level B here?** A real local dashboard, four Playwright E2E journeys, Allure directory + single-file reports, screenshots, and Playwright traces with a verified Trace Viewer.

**Does `PASS` prove I ran the commands?** No. It verifies a structurally complete zero-exit evidence attestation and required approval; execution authenticity is out of scope.

**Why is Playwright in a Python repo?** Python/uv owns the application and default gate; Node/Playwright is the dev tool for browser evidence and never enters the default `pytest` path.

**Can live model output change the verdict?** No. `live.py` validates advisory JSON; deterministic code still decides PASS/BLOCK and human gates.

**Does Promptfoo share data?** No. It uses a local provider with `--no-cache --no-share`, telemetry disabled.

**What does the MCP server expose?** `catalog`, `plan_task`, and `verify_completion` over local stdio JSON-RPC.

**Why did GitNexus previously time out?** The Windows-installed GitNexus ran under WSL with an invalid ELF native module. Linux-native 1.6.12 was linked first on PATH; it now analyzes, runs impact, and generates the wiki with local Ollama.

**Is the wiki model-generated?** Yes; it is generated from the GitNexus knowledge graph using local `qwen2.5:7b`, then copied to `docs/wiki/` with link/placeholder hygiene.

**Can optional layers run in hosted CI?** Current hosted CI runs offline + E2E/Allure. Live model, video, Promptfoo, MCP, and wiki are local-only (`NOT VERIFIED` hosted).
