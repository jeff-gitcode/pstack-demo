# 04 — Installation

## Core

```bash
uv sync --frozen
uv run python -m pstack_poc catalog
uv run pytest -q
```

## Level B (UI + E2E + Allure)

```bash
npm ci
npx playwright install chromium   # if not already cached
# Allure requires a Java runtime on PATH (~/.local/bin/java here)
JOURNEY_ALLURE_DIR=results/allure-results npm run e2e
npm run allure
npm run verify:allure
```

## Optional local tools

- **Video:** `ffmpeg`/`ffprobe`, `edge-tts`; run `uv run python scripts/journey_video.py`.
- **Live model:** start Ollama (`ollama serve`), ensure `qwen2.5:7b` is present.
- **Promptfoo:** install `promptfoo@0.126.0` in a Linux-visible npm prefix; `npm run promptfoo`.
- **Code intelligence:** `codegraph index .`; `gitnexus analyze . --index-only`; both CLIs/MCP configs should be first on PATH.

Configuration defaults are in [`.env.example`](../.env.example) and documented in [`docs/build-contract.md`](build-contract.md).
