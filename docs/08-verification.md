# 08 — Verification

Run from the repository root:

```bash
uv run pytest -q
uv run python scripts/probe_target.py
RESULTS_DIR=results/final bash scripts/run_evals.sh
uv run python scripts/prepare_regression_demo.py
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json
```

Observed locally:

- `152 passed` offline.
- `target probe: 32/32 checks passed`.
- Gate exit `0`; final line `== all demo gates passed ==`; suite `11/11`.
- Faulted compare exit `1` with 11 regressions; reverted compare exit `0`.
- Markdown validation: `38 files passed`.
- CodeGraph CLI: 37 files, 381 nodes, 955 edges; explore flow verified. GitNexus analyze timed out twice with no index and is **NOT VERIFIED**.

Hosted CI is **NOT VERIFIED**. Omitted layers are recorded in [`docs/build-contract.md`](build-contract.md) and [`docs/verification.md`](verification.md).
