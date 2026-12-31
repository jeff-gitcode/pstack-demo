# 02 — Prerequisites

| Requirement | Verified local version | Purpose |
|---|---|---|
| Python + uv | 3.14.4 / 0.11.7 | default POC, gate, probes, video orchestration |
| Node + npm | 24.22.3 / 11.19.1 | Playwright, Allure, Promptfoo, browser capture |
| Java | Temurin JRE 21.0.13.1 | Allure report CLI |
| Chromium | Playwright browser cache | E2E, Trace Viewer, video chapters |
| ffmpeg / ffprobe | 8.0.1 | video mux, subtitles, GIF, media verification |
| edge-tts | 7.4.2 | narration audio |
| Ollama | 0.21.0 with `qwen2.5:7b` | optional local live model |
| Promptfoo | 0.126.0 (local Linux npm prefix) | optional local eval |
| CodeGraph | 1.6.4 | code graph / MCP config |
| GitNexus | 1.6.12 Linux-native | graph, impact, wiki, MCP config |

No cloud keys, real accounts, or external target sites are needed. `docs/build-contract.md` records exact configuration and scope.
