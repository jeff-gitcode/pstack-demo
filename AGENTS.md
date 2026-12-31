# Repository Instructions

- Build and run this POC locally with Python and `uv`; no cloud services or credentials.
- Keep the deterministic Level A gate model-free and offline.
- Run `uv run pytest -q`, `uv run python scripts/probe_target.py`, and `RESULTS_DIR=results/final bash scripts/run_evals.sh` before claiming completion.
- Record only observed command results. Mark unexecuted or hosted-only items `NOT VERIFIED`.
- Keep synthetic fixtures in `data/`; never add secrets, tokens, or real personal data.
- Generated results live under `results/` and are not committed; small inspectable evidence lives in `docs/`.
