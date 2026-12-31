# Runtime Probe

Observed on 2026-12-31 in the local WSL2 environment.

## Toolchain

| Tool | Observed version | Used for |
|---|---|---|
| Python | 3.14.4 | core POC, gate, probes, video orchestration |
| uv | 0.11.7 | Python environment/lock |
| pytest | 9.2.0 | offline + marker-live tests |
| Node / npm | v24.22.3 / 11.19.1 | Playwright/Allure/Promptfoo dev tooling |
| Playwright | 1.66.1 | E2E, trace viewer, video recording |
| allure-playwright / allure-commandline | 3.17.0 / 2.46.2 | Allure results and reports |
| Java | OpenJDK 21.0.13.1 (Temurin JRE) | Allure CLI |
| ffmpeg / ffprobe | 8.0.1 | video mux/subtitles/verification/GIF |
| edge-tts | 7.4.2 | local-network TTS narration |
| Ollama | 0.21.0 | local model runtime |
| qwen2.5:7b | local model, 4.7 GB | live plan/evidence review |
| Promptfoo | 0.126.0 | local-provider eval |
| CodeGraph | 1.6.4 | Python/JS/TS code graph |
| GitNexus | 1.6.12 Linux-native | graph + impact + wiki |
| gh CLI | authenticated as `jeff-gitcode` | publication and hosted runs |

## Observed probes

| Probe | Command | Observed result | Exit |
|---|---|---|---|
| Offline tests | `uv run pytest -q` | `171 passed, 2 deselected` | `0` |
| Target probe | `uv run python scripts/probe_target.py` | `target probe: 32/32 checks passed` | `0` |
| Dashboard health/backend | `uv run pytest -q tests/test_ui.py tests/test_config.py` | all health/catalog/plan/verify/example/regression/port tests pass | `0` |
| E2E | `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e` | `4 passed (13.9s)`; 6 screenshots, 4 trace archives | `0` |
| Allure generate | `npm run allure` | directory + single file `2,632,425 bytes` | `0` |
| Allure verify | `npm run verify:allure` | single-file + HTTP reports + Trace Viewer verified; 4 results passed, 10 screenshots, 4 traces | `0` |
| Video record | `uv run python scripts/journey_video.py` | 90.84s MP4, 12 captions, GIF 3,806,670 bytes | `0` |
| Video post-only | `uv run python scripts/journey_video.py --post-only` | rebuilt in ~9s; same sizes/durations | `0` |
| Video verify | `uv run python scripts/verify_video.py` | `16/16 checks passed` | `0` |
| Live probe | `uv run python scripts/probe_live_model.py` | `7/7 checks passed`; qwen2.5:7b latency 10,930 ms | `0` |
| Live workflow | `uv run python scripts/run_live_workflow.py` | passed; 15,470 ms; gates preserved | `0` |
| Live tests | `uv run pytest -m live evals/test_live.py -q` | `2 passed in 23.92s` | `0` |
| Promptfoo | `npm run promptfoo` | 5 passed, 0 failed/errors; 29s; 354 completion tokens | `0` |
| MCP probe | `uv run python scripts/probe_mcp.py` | `10/10 checks passed` | `0` |
| MCP unit tests | `uv run pytest -q tests/test_mcp_server.py` | `5 passed` | `0` |
| CodeGraph scan | `codegraph index .`; `codegraph status .` | 60 files, 674 nodes, 1,561 edges; up to date | `0` |
| GitNexus analyze | `gitnexus analyze . --index-only` | 133 covered files, 1,136 nodes, 1,834 edges, 33 clusters, 46 flows | `0` |
| GitNexus impact | `gitnexus impact run_target --direction upstream` | impactedCount 3, risk LOW, epistemic exact | `0` |
| Ollama residency | `ollama ps` while loaded | qwen2.5:7b 5.4 GB, 28%/72% CPU/GPU, context 4096 | `0` |

## Environment fixes during implementation

- **GitNexus native binary:** the Windows-installed `gitnexus` on PATH under WSL failed with `lbugjs.node: invalid ELF header`, causing analyze hangs. `gitnexus doctor` exposed this; a Linux-native package already existed under `~/.local/npm-global`. Linking `~/.local/bin/gitnexus` to the Linux package fixed analysis, impact, and wiki generation.
- **Java for Allure:** no system Java was present; Temurin JRE 21 was installed under `~/.local/jre` with `~/.local/bin/java`, after which `allure --version` reported `2.34.1`.
- **Promptfoo install:** installing Promptfoo on the Windows-mounted workspace timed out; installing `promptfoo@0.126.0` globally into the Linux npm prefix succeeded in about 25s.
- **Ollama:** server was started locally with `ollama serve`; all model access was loopback-only.

Historical early failure evidence remains in `docs/evidence.md`; this file records the final working probes.
