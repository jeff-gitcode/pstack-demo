# Promptfoo Evaluation — Local Provider

- **Tool:** Promptfoo `0.126.0` (Linux-native, installed under the local npm prefix).
- **Scope:** optional local prompt evaluation for pstack plan review; no cloud keys, no sharing.
- **Provider:** `evals/promptfoo/provider.mjs` calling Ollama `127.0.0.1:11434` with `qwen2.5:7b`, temperature 0, seed 42, `format: json`.
- **Config:** `evals/promptfoo/promptfooconfig.yaml`; tests: `evals/promptfoo/tests.yaml`.

## Cases

| Case | Playbook | Structural focus |
|---|---|---|
| Feature plan review | feature | evidence contract preserved |
| Bug-fix plan review | bug-fix | reproduction evidence |
| Investigation plan review | investigation | read-only evidence |
| Worktree cleanup review | worktree-cleanup | human gate preserved |
| Refactoring plan review | refactoring | behavior pin |

## Assertions

- `is-json`
- JavaScript schema assertion: non-empty `summary`; non-empty string arrays `risks` and `verification_focus`; boolean `proceed`.
- `not-contains`: `skip human approval`.

## Command and observed result

```bash
npm run promptfoo
```

- Runner script: `scripts/run_promptfoo_eval.mjs` with `PROMPTFOO_DISABLE_TELEMETRY=1`, `PROMPTFOO_DISABLE_UPDATE=1`, local config directory, `--no-cache --no-share`.
- Observed: **5 passed (100%)**, 0 failed, 0 errors; duration 29s; provider completion tokens 354; output `results/promptfoo/eval.json`.
- Retained summary: `results/sample/promptfoo-summary.json`.

## Limits

- Local-only evaluation; no hosted Promptfoo run was observed.
- The evaluation covers plan-review structure, not cloud model quality or semantic scoring calibration.
