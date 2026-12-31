# pstack Workflow Gate POC

A local-first POC turning the linked pstack article into a working **goal → playbook route → evidence contract → strict completion verdict** loop, extended with a real dashboard, Playwright E2E + Allure evidence, narrated walkthrough video/GIF, local Ollama live review, Promptfoo eval, local MCP server, and CodeGraph/GitNexus code intelligence.

- **Repository:** [github.com/jeff-gitcode/pstack-demo](https://github.com/jeff-gitcode/pstack-demo)
- **Linked specification:** [24 条原则、22 套流程 pstack 入门指南](https://mp.weixin.qq.com/s/wTnBP4J319d_IcePF8A0Wg)
- **Supporting catalog source:** [backnotprop/pstack](https://github.com/backnotprop/pstack) @ `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`
- **Build contract:** [`docs/build-contract.md`](docs/build-contract.md)
- **Architecture:** [`docs/system-architecture.md`](docs/system-architecture.md)
- **Evidence:** [`docs/evidence.md`](docs/evidence.md), [`docs/gate-report.md`](docs/gate-report.md), [`docs/verification.md`](docs/verification.md)

![Dashboard walkthrough preview](assets/user-journey.gif)

## Status and verification

Observed locally on 2026-12-31 with Python 3.14.4, Node 24.22.3, Java 21, ffmpeg 8.0.1, Ollama 0.21.0 (`qwen2.5:7b`), Promptfoo 0.126.0, CodeGraph 1.6.4, and GitNexus 1.6.12.

| Check | Command | Observed result | Status |
|---|---|---|---|
| Offline tests | `uv run pytest -q` | `171 passed, 2 deselected` | VERIFIED |
| Catalog/route/guard probe | `uv run python scripts/probe_target.py` | `target probe: 32/32 checks passed` | VERIFIED |
| One-command gate | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | exit `0`; suite `11/11`; exact marker | VERIFIED |
| Markdown validation | `uv run python scripts/validate_markdown.py` | 64 files passed | VERIFIED |
| Faulted/reverted compare | `compare_runs.py` baseline vs faulted/reverted | faulted exit `1` (11 regressions); reverted exit `0` | VERIFIED |
| Dashboard backend | `uv run pytest -q tests/test_ui.py tests/test_config.py` | health, catalog, plan, verify, regression, ports pass | VERIFIED |
| Playwright E2E | `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e` | `4 passed (13.9s)`; 6 screenshots; 4 traces | VERIFIED |
| Allure reports | `npm run allure && npm run verify:allure` | single-file `2,632,425 bytes` + directory verified; Trace Viewer opened | VERIFIED |
| Video/GIF | `scripts/journey_video.py`; `verify_video.py`; `--post-only` | 90.84s H.264/AAC; 12 captions; `16/16`; GIF 3.8 MB | VERIFIED |
| Live model | `probe_live_model.py`; `run_live_workflow.py`; `pytest -m live` | probe `7/7`; workflow passed; live tests `2 passed` | VERIFIED |
| Promptfoo | `npm run promptfoo` | 5/5 passed, 0 failed/errors; 354 completion tokens | VERIFIED |
| MCP server | `probe_mcp.py`; `pytest tests/test_mcp_server.py` | probe `10/10`; unit tests `5 passed` | VERIFIED |
| CodeGraph | `codegraph index .`; `codegraph status .` | 60 files, 674 nodes, 1,561 edges; MCP configured | VERIFIED |
| GitNexus | `gitnexus analyze . --index-only`; `status`; `impact` | 133 covered files, 1,136 nodes, 1,834 edges; impact run verified | VERIFIED |
| GitNexus wiki | `gitnexus wiki` via local Ollama | `10 Markdown pages + HTML viewer generated (200.4s)` | `VERIFIED` |
| Hosted CI | `.github/workflows/ci.yml` (`offline` + `e2e-allure`) | `run 52971062758 on code-bearing cc89e12: success (offline + e2e-allure)` | `VERIFIED` |
| Hosted live/media/live-model/Promptfoo/wiki | Local-only layers | Not run on GitHub Actions | NOT VERIFIED |
| Article six-card OCR | No OCR tooling | Card text not extracted | NOT VERIFIED |

Generator provenance: source pack commit `efd9266` (bundle assets from `3c84260`; validation baseline `3528d5f`), bundled manifest digest `f716dd202cd8537f29a3a17fdcefebc2b212cc0a82c1b1b7680f62506c9dcb77`; installed skill symlinked to the canonical 53-file pack. Exact commands, durations, exits, and artifacts are in [`docs/evidence.md`](docs/evidence.md).

## Prerequisites

- Python `>=3.12` and `uv`
- Node `>=20` + npm (for Playwright, Allure, Promptfoo)
- Java 21 for Allure CLI
- Chromium for Playwright (`npx playwright install chromium` if not cached)
- Optional layers: `ffmpeg`/`ffprobe`, `edge-tts`, local Ollama with `qwen2.5:7b`, Promptfoo `0.126.0`, CodeGraph/GitNexus CLIs

No cloud keys or external target sites are required.

## Quick start

### Default deterministic gate

```bash
uv sync --frozen
uv run python -m pstack_poc catalog
uv run python -m pstack_poc plan --request data/examples/feature_plan.json
uv run python -m pstack_poc verify --request data/examples/verified_completion.json
uv run python -m pstack_poc verify --request data/examples/unverified_completion.json  # exit 3 / BLOCK
uv run pytest -q
uv run python scripts/probe_target.py
RESULTS_DIR=results/final bash scripts/run_evals.sh
```

### Dashboard + Playwright E2E + Allure

```bash
uv run python ui/app.py                      # http://127.0.0.1:8765
npm ci
JOURNEY_ALLURE_DIR=results/allure-results npm run e2e
npm run allure
npm run verify:allure
```

### Video/GIF

```bash
uv run python scripts/journey_video.py       # requires results/allure-single.html + edge-tts + ffmpeg
uv run python scripts/verify_video.py
uv run python scripts/journey_video.py --post-only
uv run python scripts/verify_video.py
```

### Optional live model, Promptfoo, MCP

```bash
ollama serve &
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py
uv run pytest -m live evals/test_live.py -q
npm run promptfoo
uv run python scripts/probe_mcp.py
```

### Code intelligence

```bash
codegraph index .
codegraph status .
gitnexus analyze . --index-only
gitnexus status
gitnexus impact run_target --direction upstream
```

## How it works

```mermaid
flowchart LR
    USER["User / Reviewer"] --> CLI["pstack_poc.cli:main"]
    USER --> UI["ui/app.py dashboard"]
    CLI --> APP["pstack_poc.app:run_target"]
    UI --> SUB["real CLI subprocesses"] --> APP
    APP --> CAT["catalog.load_catalog"]
    APP --> ROUTE["routing.route_playbook"]
    APP --> PLAN["planner.build_plan"]
    APP --> VER["verifier.verify_completion"]
    PLAN --> ROUTE
    VER --> PLAN
    E2E["Playwright tests/e2e"] --> UI
    E2E --> ALLURE["Allure results → reports → verifier"]
    VIDEO["journey_video + Playwright recordVideo"] --> UI
    VIDEO --> ALLURE
    LIVE["live.py + Ollama"] --> APP
    PF["Promptfoo local provider"] --> LIVE
    MCP["mcp_server stdio"] --> APP
    CG["CodeGraph + GitNexus indexes"] --> APP
```

1. **Catalog (`CATALOG`)** validates exactly 24 principles, 22 playbooks, 60 skills, 2 subagents, unique IDs, and resolved references.
2. **Plan (`PLAN`)** requires a goal and done criteria, routes by scored trigger phrases or valid override, and composes principles, skills, subagent, checkpoints, human-gate status, and one evidence requirement per criterion.
3. **Clarify (`CLARIFY`)** is returned for incomplete, ambiguous, unmatched, or unknown inputs.
4. **Verify (`PASS` / `BLOCK`)** requires complete evidence per criterion (non-empty command, integer `exit_code == 0`, non-empty artifact, no failing/malformed entry) plus `human_approved: true` for gated playbooks.
5. **Dashboard** exposes every core action through real CLI/script subprocesses; no responses are mocked.
6. **Browser evidence** drives four real journeys, generates Allure directory + single-file reports, and verifies them including Playwright Trace Viewer.
7. **Optional layers** add narrated video/GIF, advisory Ollama review, Promptfoo local eval, a stdio MCP server, and graph/wiki evidence without weakening the deterministic gate.

## Dashboard and E2E journeys

| Journey | UI action | Evidence |
|---|---|---|
| UJ-E2E-01 Catalog & probe | Run catalog, Run target probe | counts 24/22/60/2; probe 32/32; 2 screenshots |
| UJ-E2E-02 Plan | Fill goal/criteria/constraints, Build plan | PLAN / Feature playbook; screenshot |
| UJ-E2E-03 Verify | Load verified/unverified example, Verify | PASS then BLOCK; 2 screenshots |
| UJ-E2E-04 Regression | Run regression comparison | faulted YES, reverted YES; screenshot |

Each test runs in a fresh browser context with Playwright trace `on`; Allure results record 4 passed tests, 10 screenshot attachments, and 4 trace archives.

## Configuration

| Option | Default | Enforcement |
|---|---|---|
| `PSTACK_MODE` | `deterministic` | Only deterministic accepted |
| `PSTACK_CATALOG` | `data/pstack_catalog.json` | Missing/invalid catalog fails clearly |
| `RESULTS_DIR` | `results` | Generated output root |
| `PSTACK_UI_PORT` | `8765` | Integer 1–65535 for dashboard/Playwright webServer |
| `JOURNEY_ALLURE_DIR` | `results/allure-results` | Allure results directory for E2E/report scripts |
| `PSTACK_OLLAMA_URL` | `http://127.0.0.1:11434` | Loopback Ollama endpoint |
| `PSTACK_LIVE_MODEL` | `qwen2.5:7b` | Approved local model |
| `DEMO_FAULT` | unset | Opt-in runner fault only |

## Repository layout

| Path | Purpose |
|---|---|
| `src/pstack_poc/` | Core catalog/routing/planner/verifier, CLI, live review, MCP server |
| `ui/` | Local dashboard server + HTML/JS |
| `evals/`, `tests/` | Deterministic scenarios, offline tests, live tests, E2E specs |
| `data/` | Catalog, route probes, synthetic examples |
| `scripts/` | Probes, gate, regression, Markdown, Allure, video, live, Promptfoo, MCP |
| `docs/` | Requirements, contracts, specs, architecture, evidence, journeys, training, wiki |
| `prompts/` | Reusable prompts: adoption, architecture, docs, E2E plan/implementation, video |
| `assets/user-journey.gif` | Committed 1280×720 4 fps silent walkthrough preview |
| `results/sample/` | Committed small inspectable evidence; other `results/*` generated/ignored |
| `.github/workflows/ci.yml` | Hosted CI: offline + E2E/Allure jobs |

## Evidence retention and limits

- Generated `results/final/`, `results/regression-demo/`, `results/allure-*`, `results/e2e-*`, `results/journey-video/`, `results/live/`, `results/promptfoo/`, `results/mcp/`, `node_modules/`, `.gitnexus/`, and `.codegraph-wsl/` are ignored.
- Committed small evidence: `results/sample/` (16 files, ~284 KB) plus `assets/user-journey.gif` (3.8 MB).
- The verifier validates structured evidence attestations; it does not re-execute cited commands or authenticate artifacts.
- Live model output is advisory; Promptfoo checks structure, not semantic model quality; video/GIF were verified with ffprobe/ffmpeg/sampled-frame checks, not manual viewing of every frame.
- Article detail cards are images and were not OCRed.
- Hosted CI runs deterministic gate + E2E/Allure; live model, video, Promptfoo, MCP, and wiki layers are local-only (**NOT VERIFIED** hosted).

## Reuse this POC

1. Read [`docs/build-contract.md`](docs/build-contract.md) and [`docs/system-architecture.md`](docs/system-architecture.md).
2. Replace the catalog/routing data and scenarios with your target; keep the `PASS`/`BLOCK` invariants.
3. Adopt only the prompts/layers approved for your scope from [`prompts/`](prompts/).
4. Re-run default gate, relevant Level B/optional checks, Markdown validation, code indexing, and hosted CI before publication.

## Documentation index

- **Usage playbook:** [`plan.md`](plan.md) — how to use pstack with this POC for projects, features, bug fixes, refactors, performance, investigation, and reviews
- **Contracts:** [`docs/input-requirements.md`](docs/input-requirements.md), [`docs/build-contract.md`](docs/build-contract.md), [`docs/traceability.md`](docs/traceability.md), [`docs/poc-plan.md`](docs/poc-plan.md)
- **Specifications:** [`docs/current-state-spec.md`](docs/current-state-spec.md), [`docs/target-state-spec.md`](docs/target-state-spec.md), [`docs/implementation-prompt.md`](docs/implementation-prompt.md)
- **Architecture:** [`docs/system-architecture.md`](docs/system-architecture.md), [`docs/framework-notes.md`](docs/framework-notes.md), [`docs/runtime-probe.md`](docs/runtime-probe.md)
- **Evidence:** [`docs/evidence.md`](docs/evidence.md), [`docs/gate-report.md`](docs/gate-report.md), [`docs/verification.md`](docs/verification.md), [`docs/lessons-learned.md`](docs/lessons-learned.md), [`docs/experience.md`](docs/experience.md)
- **Journeys:** [`docs/user-journey-e2e-plan.md`](docs/user-journey-e2e-plan.md), [`docs/user-journeys/`](docs/user-journeys/), [`docs/acceptance-criteria/`](docs/acceptance-criteria/), [`docs/test-matrix/traceability.md`](docs/test-matrix/traceability.md)
- **Layer evidence:** [`docs/video-evidence.md`](docs/video-evidence.md), [`docs/live-model-probe.md`](docs/live-model-probe.md), [`docs/promptfoo-eval.md`](docs/promptfoo-eval.md), [`docs/local-agent-and-mcp.md`](docs/local-agent-and-mcp.md), [`docs/wiki/`](docs/wiki/)
- **Training:** [`docs/01-overview.md`](docs/01-overview.md) through [`docs/11-quality-checklist.md`](docs/11-quality-checklist.md)
- **Prompts:** [`prompts/adopt-this-poc.md`](prompts/adopt-this-poc.md), [`prompts/generate-system-architecture.md`](prompts/generate-system-architecture.md), [`prompts/generate-docs.md`](prompts/generate-docs.md), E2E plan/implementation and video prompts
