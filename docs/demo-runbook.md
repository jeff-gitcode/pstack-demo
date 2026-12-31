# Demo Runbook — pstack Workflow Gate POC

Run everything from the repository root.

## 1. Sync dependencies

```bash
uv sync --frozen
```

## 2. Show catalog integrity

```bash
uv run python -m pstack_poc catalog
```

Expected: `decision: CATALOG`, counts `24 / 22 / 60 / 2`, exit `0`.

## 3. Produce a plan

```bash
uv run python -m pstack_poc plan --request data/examples/feature_plan.json
```

Expected: `decision: PLAN`, playbook `feature`, 5 principles, 5 skills, 2 evidence requirements, exit `0`.

## 4. Show PASS and BLOCK

```bash
uv run python -m pstack_poc verify --request data/examples/verified_completion.json
uv run python -m pstack_poc verify --request data/examples/unverified_completion.json
```

Expected: first command `PASS` with exit `0`; second command `BLOCK` with exit `3` and `missing_evidence`.

## 5. Run offline tests and probe

```bash
uv run pytest -q
uv run python scripts/probe_target.py
```

Expected: `152 passed`; `target probe: 32/32 checks passed`.

## 6. Run the one-command gate

```bash
RESULTS_DIR=results/final bash scripts/run_evals.sh
```

Expected: exit `0`; final line exactly `== all demo gates passed ==`; generated export at `results/final/run_export.json`.

## 7. Demonstrate regression detection

```bash
uv run python scripts/prepare_regression_demo.py
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json
```

Expected: faulted compare exits `1` with 11 pass-to-fail regressions; reverted compare exits `0` with `OK: no regression (tolerance=0.05)`.

## 8. Show a clarification guard

```bash
printf '{"goal":"Refactor the importer","done_criteria":[]}\n' > /tmp/empty-criteria.json
uv run python -m pstack_poc plan --request /tmp/empty-criteria.json
```

Expected: `CLARIFY`, exit `2`.
