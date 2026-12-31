# 09 — Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `Unsupported mode 'live'` | `PSTACK_MODE` is not deterministic | `export PSTACK_MODE=deterministic` |
| `cannot read catalog...` | Bad `PSTACK_CATALOG` path | Point to `data/pstack_catalog.json` or unset |
| E2E fails to start server | Port `8765` in use or `ui/app.py` fails | Set another `PSTACK_UI_PORT`; check `uv run python ui/app.py` |
| `allure` says `JAVA_HOME is not set` | No Java on PATH | Install Java 21 / link `~/.local/bin/java`; verify `allure --version` |
| `npm run e2e` cannot find Chromium | Browser not installed | `npx playwright install chromium` |
| Trace Viewer check fails | Trace archive invalid or port collision | Re-run E2E; check trace ZIP has `trace.trace`; verifier picks a free port |
| `edge-tts` fails | Network/TTS unavailable | Check `edge-tts --version` and network; rerun video |
| `ffmpeg ... subtitles` fails | ffmpeg built without libass | Install ffmpeg with `subtitles` filter; check `ffmpeg -filters` |
| `gitnexus analyze` hangs | Windows-installed GitNexus under WSL (`lbugjs.node: invalid ELF header`) | Ensure Linux-native GitNexus is first on PATH; run `gitnexus doctor` |
| Ollama connection refused | Local server not running | Start `ollama serve`; check `curl http://127.0.0.1:11434/api/tags` |
| Live workflow schema error | Model returned non-JSON/wrong fields | Re-run with `qwen2.5:7b`; inspect `results/live/`; parser requires strict JSON |
| Promptfoo command hangs | Windows shim used in WSL | Use Linux-native `promptfoo` installed in Linux npm prefix; check `which promptfoo` |
| `npm ci` slow/fails on `/mnt/d` | Windows-mounted npm I/O | Keep lockfile; use Linux FS cache; retry |
| Markdown validator reports broken generated wiki links | Flat GitNexus filenames/placeholders | Fix copied wiki links to real filenames; remove placeholders; do not broadly exclude docs/wiki |

Known boundaries: verifier accepts structured evidence attestations and does not re-run cited commands; live model is advisory; default gate never calls optional layers.
