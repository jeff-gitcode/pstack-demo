# Repository Instructions

- Build and run locally with Python + `uv`; no cloud keys, external targets, or real PII.
- Keep the default deterministic gate model-free and offline: `uv run pytest -q`, `uv run python scripts/probe_target.py`, and `RESULTS_DIR=results/final bash scripts/run_evals.sh` (exact final marker `== all demo gates passed ==`).
- Level B is separate: `npm ci`, `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e`, `npm run allure`, `npm run verify:allure`. Requires Java 21 + Chromium; never move browser tests into default pytest.
- Optional local layers: `scripts/journey_video.py` / `verify_video.py`; `probe_live_model.py` / `run_live_workflow.py` / `pytest -m live`; `npm run promptfoo`; `scripts/probe_mcp.py`; `codegraph` and `gitnexus` indexes/wiki.
- Live Ollama output is advisory; never let it override deterministic `PASS`/`BLOCK` or human gates.
- Commit only small inspectable evidence under `results/sample/` plus `assets/user-journey.gif`; keep generated reports/media/live/Promptfoo/MCP records, `node_modules/`, `.gitnexus/`, and `.codegraph-wsl/` ignored.
- Run `scripts/validate_markdown.py` after doc changes. Update evidence with observed results only; mark hosted-only/unexecuted items `NOT VERIFIED`.
- CodeGraph is indexed under `.codegraph-wsl/`; GitNexus must be the Linux-native binary first on PATH (`~/.local/bin/gitnexus`), not the Windows shim.
- Generated GitNexus wiki is copied to `docs/wiki/` only after normalizing links/placeholders; do not broadly exclude authored docs from validation.
