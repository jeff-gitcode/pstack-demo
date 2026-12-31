# Build Contract — pstack Workflow Gate POC

- **Target repository:** `/mnt/d/dev/pstack-demo`; published at https://github.com/jeff-gitcode/pstack-demo.
- **Linked specification:** https://mp.weixin.qq.com/s/wTnBP4J319d_IcePF8A0Wg
- **Supporting source:** https://github.com/backnotprop/pstack @ `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`
- **Evidence scope:** Level A deterministic gate **plus** Level B real UI + Playwright E2E + Allure, walkthrough video/GIF, local Ollama live-model layer, Promptfoo local eval, local MCP server, and GitNexus wiki. Video/live/Promptfoo/MCP/wiki are optional layers that never weaken the deterministic Level A gate.
- **Stack decision:** Python `>=3.12` runtime; `uv` + `uv.lock`; Node 24 + Playwright/Allure tooling; local ffmpeg/edge-tts/Ollama/Promptfoo/Java for optional evidence layers.
- **Policy:** Local-only, deterministic default, synthetic fixtures, no cloud keys, no external target sites, no secrets or real PII.
- **Generator pack provenance:** `codeflow-demo` source pack head `efd9266` (bundle assets from `3c84260`; validation baseline `3528d5f`); source-pack hosted CI runs `52958559825` and `52961175086` succeeded; installed skill symlinked to the canonical 53-file pack; bundle digest `f716dd202cd8537f29a3a17fdcefebc2b212cc0a82c1b1b7680f62506c9dcb77`.

## Decision record

| Decision | Choice | Rationale |
|---|---|---|
| Language/runtime | Python `>=3.12` (3.14.4 observed); Node 24 for browser/evidence tooling | Keeps Python default gate; Playwright/Allure ecosystem is Node-native |
| Dependency manager | `uv` + `uv.lock`; `npm` + `package-lock.json` | Reproducible Python and E2E dependencies |
| Test framework | `pytest` 9.2.0 offline; Playwright 1.66.1 E2E | Deterministic Python gate and real browser evidence |
| Domain scope | Catalog, routing, planning, evidence verification | pstack article contract |
| Target runtime | Standard library, deterministic | Default gate is model-free and local |
| UI | Local stdlib `ThreadingHTTPServer` at `127.0.0.1:8765`, static HTML/JS | No UI framework dependency; every control invokes real CLI subprocesses |
| E2E/Allure | Playwright 1.66.1, allure-playwright 3.17.0, allure-commandline 2.46.2, Java 21 | Real browser journeys, screenshots, traces, directory + single-file reports |
| Video/GIF | Chromium recordVideo + edge-tts 7.4.2 + ffmpeg 8.0.1 | Real UI walkthrough, narration, burned subtitles, verified media, portable GIF |
| Live model | Ollama 0.21.0 local `qwen2.5:7b`, advisory only | Approved local model; deterministic gate remains authoritative |
| Promptfoo | Promptfoo 0.126.0 local provider, `--no-cache --no-share` | Optional local plan-review eval, no cloud keys |
| MCP | Local pstack stdio MCP server + CodeGraph/GitNexus MCP config | Real tool interface and verified local code intelligence |
| Code intelligence | CodeGraph 1.6.4 + GitNexus 1.6.12 Linux-native | CLI indexes, impact/explore evidence, GitNexus wiki |
| CI | `.github/workflows/ci.yml`: `offline` + `e2e-allure` jobs | Hosted CI covers deterministic gate and browser/Allure layer |
| Evidence retention | Commit `results/sample/` small evidence + `assets/user-journey.gif`; ignore generated reports/media/live records | Inspectable after clone without storing large regenerated outputs |

## Repository and layer mapping

| Layer | Paths |
|---|---|
| Core Python | `src/pstack_poc/{app,catalog,config,domain,faults,planner,routing,verifier,compare,run_context,cli}.py` |
| Local live review | `src/pstack_poc/live.py` |
| Local MCP server | `src/pstack_poc/mcp_server.py` |
| Dashboard | `ui/app.py`, `ui/index.html` |
| E2E/Allure | `playwright.e2e.config.ts`, `tests/e2e/dashboard.spec.ts`, `scripts/clean_e2e.mjs`, `scripts/generate_allure_report.mjs`, `scripts/verify_allure_report.mjs` |
| Video/GIF | `scripts/journey_video.py`, `scripts/record_video_chapters.mjs`, `scripts/verify_video.py` |
| Live/Promptfoo/MCP probes | `scripts/probe_live_model.py`, `scripts/run_live_workflow.py`, `evals/test_live.py`, `evals/promptfoo/`, `scripts/run_promptfoo_eval.mjs`, `scripts/probe_mcp.py` |
| Offline gate/harness | `evals/`, `tests/`, `scripts/run_evals.sh`, `scripts/run_suite.py`, `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py`, `scripts/probe_target.py`, `scripts/validate_markdown.py` |
| Generated/ignored outputs | `results/final/`, `results/regression-demo/`, `results/allure-results/`, `results/allure-report/`, `results/allure-single.html`, `results/allure-verification/`, `results/e2e-screenshots/`, `results/journey-video/`, `results/live/`, `results/promptfoo/`, `results/mcp/`, `.gitnexus/`, `.codegraph-wsl/`, `node_modules/` |
| Retained inspectable evidence | `results/sample/`, `assets/user-journey.gif` |

## Canonical command manifest

### Default Level A gate (model-free, offline)

| Entry point | Purpose | Required behavior |
|---|---|---|
| `uv run pytest -q` | Offline unit + deterministic scenario tests | Exit `0` only when all pass; `live` marker deselected |
| `uv run python scripts/probe_target.py` | Catalog, 22 routes, guards | Exit `0` only when all probe checks pass |
| `RESULTS_DIR=results/final bash scripts/run_evals.sh` | One-command gate | Sets deterministic mode, runs tests, probe, scenario suite, Markdown validation; exit `0` only on success; final line exactly `== all demo gates passed ==` |
| `uv run python scripts/run_suite.py --export <path>` | Deterministic suite export | Exit `0` only when all 11 scenarios pass |
| `uv run python scripts/prepare_regression_demo.py` | Regression exports | Writes baseline/faulted/reverted JSON |
| `uv run python scripts/compare_runs.py <baseline> <candidate>` | Regression compare | Exit `1` on regression, `0` otherwise; tolerance 0.05 |
| `uv run python scripts/validate_markdown.py` | Authored Markdown quality | Relative links, tables, code fences, placeholders; excludes generated results and tool-vendored docs |

### Level B UI + E2E + Allure

| Entry point | Purpose | Required behavior |
|---|---|---|
| `uv run python ui/app.py` | Local dashboard | Binds `127.0.0.1:${PSTACK_UI_PORT:-8765}`; controls invoke real subprocesses |
| `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e` | Browser journeys | Starts real dashboard, fresh contexts, 4 tests, screenshots + traces, Allure results |
| `npm run allure` | Allure reports | Generates `results/allure-report/` and `results/allure-single.html` |
| `npm run verify:allure` | Browser verification | Single-file `file://`, HTTP directory report, Trace Viewer open; writes screenshots + summary |

### Optional video/GIF/live/Promptfoo/MCP/wiki layers

| Entry point | Purpose | Required behavior |
|---|---|---|
| `uv run python scripts/journey_video.py` | Record walkthrough + GIF | Real UI/Allure chapters, edge-tts narration, burned subtitles, H.264/AAC MP4, 1280×720 4 fps GIF |
| `uv run python scripts/journey_video.py --post-only` | Post-processing rebuild | Reuses raw clips/audio/manifest; rebuilds captions/mux/GIF |
| `uv run python scripts/verify_video.py` | Video/GIF verification | Exit `0` only on media/frame/audio/GIF checks; writes `verification.json` |
| `uv run python scripts/probe_live_model.py` | Local Ollama probe | Model availability, structured review, deterministic guard cases |
| `uv run python scripts/run_live_workflow.py` | Full live workflow | Routes plan/evidence review nodes through local model while preserving PASS/BLOCK gates |
| `uv run pytest -m live evals/test_live.py -q` | Marker-live tests | Excluded from default gate; live probe + workflow tests |
| `npm run promptfoo` | Promptfoo local eval | 5 cases, local provider, `--no-cache --no-share`; no cloud telemetry |
| `uv run python scripts/probe_mcp.py` | MCP stdio probe | Initialize, tools/list, catalog, plan, PASS/BLOCK verify, error paths |
| `codegraph status .` / `codegraph explore ...` | CodeGraph evidence | Current local index and call-path queries |
| `gitnexus status` / `gitnexus impact ...` | GitNexus evidence | Index status, impact/blast radius, change detection |

## Configuration truth

| Option | Default | Enforced by |
|---|---|---|
| `PSTACK_MODE` | `deterministic` | `config.py`; unsupported modes rejected |
| `PSTACK_CATALOG` | `data/pstack_catalog.json` | `catalog.py`; missing/invalid file fails |
| `RESULTS_DIR` | `results` | runner/scripts |
| `PSTACK_UI_PORT` | `8765` | `config.get_ui_port`; integer 1–65535 |
| `JOURNEY_ALLURE_DIR` | `results/allure-results` | Playwright config, Allure generate/verify scripts |
| `PSTACK_OLLAMA_URL` | `http://127.0.0.1:11434` | local provider, live probe/workflow |
| `PSTACK_LIVE_MODEL` | `qwen2.5:7b` | local provider, live probe/workflow |
| `DEMO_FAULT` | unset | opt-in `run_suite.py` fault only |

`PSTACK_UI_BASE_URL` is an internal recorder handoff to the chapter-recording script; `PROMPTFOO_*` variables are set by `scripts/run_promptfoo_eval.mjs` to disable telemetry/update checks and keep config inside `results/promptfoo/config`.

## Data contracts

| Artifact | Required fields / behavior |
|---|---|
| Scenario/run export | Existing Level A fields unchanged |
| Dashboard HTTP JSON | `ok`, `exit_code`, `duration_ms`, `command`, `stdout`, `stderr`, `output` (parsed CLI JSON); regression adds `steps`, `faulted_regression`, `reverted_clean` |
| E2E | 4 Playwright tests, fresh context, trace on, screenshots on; Allure results under `JOURNEY_ALLURE_DIR` |
| Allure verification summary | `results`, `passed`, `screenshots`, `traces`, single-file/directory verification flags, `traceViewerOpened`, screenshot path |
| Video manifest | voice, chapters (id/title/text/audio/audio_duration/duration/duration_ms), outputs (video/captions/gif/durations/sizes) |
| Video verification | `passed`, checks, video metadata, caption counts, sampled frame hashes, GIF metadata |
| Live probe/workflow | model, URL, latency, structured review, decision checks, status; generated records gitignored |
| Promptfoo eval | eval JSON under `results/promptfoo/`; 5 cases; 0 failures/errors; local provider |
| MCP | JSON-RPC 2.0 stdio; tools `catalog`, `plan_task`, `verify_completion`; `content` + `structuredContent` |

## Out-of-scope layers and boundaries

- Cloud/hosted LLM providers, cloud Promptfoo sharing, and cloud telemetry: not used.
- Real external websites, real credentials, real PII: out of scope.
- Hosted execution of media/video/live-model/Promptfoo layers: local-only; hosted CI covers deterministic gate + E2E/Allure.
- Promptfoo semantic model-quality calibration beyond structural schema checks: not performed.
- GitNexus wiki generation uses local Ollama; no cloud provider.

## Evidence retention policy

- Commit small inspectable evidence under `results/sample/` (core CLI, E2E/Allure verification summary/screenshots, video verification, Promptfoo summary, live probe/workflow, MCP probe, codegraph/gitnexus status) and the GIF at `assets/user-journey.gif`.
- Generated reports, raw video/audio/normalized clips, full Promptfoo output, live records, E2E artifacts, Playwright traces, `results/final/`, `results/regression-demo/`, `node_modules/`, `.gitnexus/`, and `.codegraph-wsl/` are ignored.
- Docs cite only observed commands/results; unexecuted/unavailable/hosted-only items are explicitly `NOT VERIFIED`.
