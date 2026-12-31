# 03 — Architecture

```mermaid
flowchart LR
    CLI["pstack_poc.cli:main"] --> APP["pstack_poc.app:run_target"]
    UI["ui/app.py HTTP server"] --> SUB["real CLI subprocesses"]
    SUB --> APP
    E2E["Playwright tests/e2e"] --> UI
    E2E --> ALLURE["Allure results -> reports -> verifier"]
    APP --> CAT["catalog.load_catalog"]
    APP --> PLAN["planner.build_plan"]
    APP --> VER["verifier.verify_completion"]
    PLAN --> ROUTE["routing.route_playbook"]
    VER --> PLAN
    LIVE["live.py Ollama review"] --> APP
    PF["Promptfoo local provider"] --> LIVE
    MCP["mcp_server stdio"] --> APP
    VIDEO["journey_video + record_video_chapters"] --> UI
    VIDEO --> ALLURE
    CG["CodeGraph / GitNexus indexes"] --> APP
```

- **Default path:** pure Python functions; no model, network, or browser.
- **Dashboard:** stdlib `ThreadingHTTPServer` at `127.0.0.1`; controls run real Python subprocesses and render their actual outputs.
- **E2E/Allure:** Playwright starts the dashboard, runs four fresh-context journeys, captures screenshots/traces; Allure generates directory and single-file reports; a verifier opens both reports and the Trace Viewer.
- **Optional:** video pipeline records the real dashboard/Allure page with TTS + burned captions; live model is advisory only; Promptfoo exercises local plan-review structure; MCP wraps the same `run_target`; CodeGraph/GitNexus provide graph evidence and wiki.

Full source-cited design: [`docs/system-architecture.md`](system-architecture.md).
