# Framework and Dependency Notes

## Observed framework behavior

- **Runtime:** Python 3.14.4 is available; `.python-version` pins `3.14`, while `pyproject.toml` accepts `>=3.12`.
- **Package manager:** uv 0.11.7 is installed. `uv_build` is available for the build backend; the POC uses a `src/` layout.
- **Tests:** pytest is the only dev dependency. `addopts = "-m 'not e2e and not live'"` keeps default tests offline and side-effect free.
- **No model framework:** the target is deterministic; semantic evaluators, judges, trajectories, and model calibration are not applicable.

## Verified source behavior from upstream

At pstack commit `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`:

- `find skills -mindepth 1 -maxdepth 1 -type d | wc -l` => `60`.
- `find skills -maxdepth 2 -type d -name 'principle-*' | wc -l` => `24`.
- `find skills/poteto-mode/playbooks -maxdepth 1 -type f | wc -l` => `22`.
- `find agents -maxdepth 1 -type f | wc -l` => `2` (`poteto-agent.md`, `comment-sicko.md`).
- `skills/poteto-mode/SKILL.md` defines the playbook list and the four-layer rule: principles decide, playbooks organize, skills execute, subagents collaborate.

## Design consequences

- Routing and playbook metadata are data, not sprawling conditionals (`Model the Domain`).
- External JSON is parsed and validated at the boundary; internal functions trust typed data (`Boundary Discipline`).
- The gate is rule-based, deterministic, and model-free; no calibration thresholds are required.
- The verifier checks evidence structure and status only; it does not execute or authenticate commands. This is a documented limitation, not a mock of execution.

## Level B and optional-layer notes

- **Dashboard:** `ui/app.py` uses Python's standard `ThreadingHTTPServer`; `ui/index.html` contains inline CSS/JS. API handlers write temporary request JSON under `results/ui-requests/` and invoke `sys.executable -m pstack_poc ...`. `/api/regression` chains `prepare_regression_demo.py` + two `compare_runs.py` calls. Health endpoint `/health` returns `{"status":"ok"}`.
- **Playwright:** `playwright.e2e.config.ts` uses a dedicated `PSTACK_UI_PORT`, `webServer` health URL, fresh context per test, `trace: 'on'`, `screenshot: 'on'`, and Allure results dir from `JOURNEY_ALLURE_DIR`.
- **Allure:** `generate_allure_report.mjs` calls `allure-commandline` for the directory report and inlines CSS/JS/images into `results/allure-single.html` as data URIs. `verify_allure_report.mjs` serves the directory report on loopback HTTP with a path-traversal guard, opens both reports in Chromium, validates result status/count (4), screenshots/traces (10/4), verifies ZIP `trace.trace`, and launches `playwright show-trace <zip> -h 127.0.0.1 -p <free-port>` to open the real Trace Viewer and save its screenshot.
- **Video:** `record_video_chapters.mjs` records each chapter in a fresh Playwright context with `recordVideo` (1280×720), performs real dashboard actions, and waits to the chapter duration derived from narration. `journey_video.py` generates edge-tts audio first, writes `manifest.json`, records chapters, normalizes each to H.264/AAC MP4, concatenates, burns SRT subtitles via ffmpeg/libass, and creates a 4× time-lapse GIF with palettegen/paletteuse. `--post-only` reuses raw/audio assets and rebuilds captions/mux/GIF.
- **Live model:** `src/pstack_poc/live.py` calls `/api/generate` with `stream:false`, `format:"json"`, `temperature:0`, `seed:42`; validates response schema deterministically. `plan-reviewer` and `evidence-auditor` outputs are advisory; the verifier decision remains deterministic. `evals/test_live.py` is marked `live` and excluded by default.
- **Promptfoo:** `evals/promptfoo/provider.mjs` is a Promptfoo provider class (`id()` + `callApi()`) calling Ollama. Config uses `file://provider.mjs` and `tests: file://tests.yaml`; assertions are `is-json`, a structural JavaScript validator, and `not-contains`. Runner disables telemetry/update checks and uses `--no-cache --no-share`.
- **MCP:** `src/pstack_poc/mcp_server.py` implements JSON-RPC 2.0 line-delimited MCP with `initialize`, `notifications/initialized`, `ping`, `tools/list`, and `tools/call`. Results return `content` JSON text and `structuredContent`.
- **GitNexus/CodeGraph:** Windows GitNexus under WSL had `lbugjs.node: invalid ELF header`; Linux-native `gitnexus` under `~/.local/npm-global` was linked into `~/.local/bin` so it wins on PATH. CodeGraph uses `.codegraph-wsl/` on this Windows-drive workspace; both generated dirs are gitignored.
