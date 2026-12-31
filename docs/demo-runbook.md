# Demo Runbook — pstack Workflow Gate POC

## Default Level A demo

```bash
uv sync --frozen
uv run python -m pstack_poc catalog
uv run python -m pstack_poc plan --request data/examples/feature_plan.json
uv run python -m pstack_poc verify --request data/examples/verified_completion.json
uv run python -m pstack_poc verify --request data/examples/unverified_completion.json   # exit 3
uv run pytest -q
uv run python scripts/probe_target.py
RESULTS_DIR=results/final bash scripts/run_evals.sh
```

## Level B dashboard + E2E + Allure

```bash
uv run python ui/app.py                       # http://127.0.0.1:8765
# in another terminal:
npm ci
JOURNEY_ALLURE_DIR=results/allure-results npm run e2e
npm run allure
npm run verify:allure
```

Open `results/allure-single.html` or serve `results/allure-report/`.

## Video/GIF

```bash
uv run python scripts/journey_video.py        # needs results/allure-single.html + edge-tts + ffmpeg
uv run python scripts/verify_video.py
uv run python scripts/journey_video.py --post-only
uv run python scripts/verify_video.py
```

## Regression

```bash
uv run python scripts/prepare_regression_demo.py
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json   # 1
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json  # 0
```

## Optional live model, Promptfoo, MCP

```bash
ollama serve &
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py
uv run pytest -m live evals/test_live.py -q
npm run promptfoo
uv run python scripts/probe_mcp.py
```

## Code intelligence

```bash
codegraph index .
codegraph status .
gitnexus analyze . --index-only
gitnexus status
gitnexus impact run_target --direction upstream
# wiki via local Ollama:
OPENAI_API_KEY=local-ollama GITNEXUS_API_KEY=local-ollama gitnexus wiki . --force \
  --provider openai --model qwen2.5:7b --base-url http://127.0.0.1:11434/v1 \
  --allow-insecure-connection 127.0.0.1 --concurrency 2 --timeout 300 --retries 2
```
