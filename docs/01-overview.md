# 01 — Overview

This POC turns the linked pstack article into an executable workflow gate plus real evidence layers.

- **Level A (default):** catalog validation (24/22/60/2), 22-playbook routing, plan/evidence contract, strict `PASS`/`BLOCK` verifier, human gates.
- **Level B:** local dashboard, 4 Playwright journeys, Allure directory + single-file reports, screenshots and traces, verified Trace Viewer.
- **Optional layers:** narrated walkthrough video/GIF, local Ollama live review, Promptfoo local eval, local MCP server, CodeGraph/GitNexus indexes, GitNexus wiki.
- **Default gate:** deterministic, model-free, offline; optional layers are separate commands and never weaken it.

Observed final counts: 171 offline tests passed with 2 live tests deselected; probe 32/32; deterministic suite 11/11; E2E 4 passed; video verification 16/16; live workflow passed; Promptfoo 5/5; MCP probe 10/10.

See [`README.md`](../README.md), [`docs/build-contract.md`](build-contract.md), and [`docs/verification.md`](verification.md).
