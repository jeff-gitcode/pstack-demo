# 04 — Installation

```bash
uv sync --frozen
```

This creates `.venv/`, installs the locked dev dependency (`pytest 9.2.0`) and the local `pstack-poc` package. No runtime dependencies, model runtime, browser, or credentials are required.

Verify the environment:

```bash
uv run python --version
uv run python -m pstack_poc catalog
uv run pytest -q
```

Expected catalog counts are 24 principles, 22 playbooks, 60 skills, and 2 subagents. Configuration is read from `PSTACK_MODE`, `PSTACK_CATALOG`, and `RESULTS_DIR`; see [`.env.example`](../.env.example). Only `PSTACK_MODE=deterministic` is supported.
