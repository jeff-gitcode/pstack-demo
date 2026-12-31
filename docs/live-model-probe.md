# Live Model Probe — Local Ollama

- **Scope:** optional live-model layer approved for `pstack-demo`; deterministic gate remains the default and authoritative decision path.
- **Runtime:** Ollama `0.21.0` on `http://127.0.0.1:11434`.
- **Approved model:** `qwen2.5:7b` (locally present, 4.7 GB).
- **Other local models present but not used/calibrated:** `qwen3:1.7b`, `phi4-mini:latest`, `qwen2.5:3b`, `llama3.2:3b`, `qwen3:4b`, `openbmb/minicpm5-2b:latest`, `qwen3-embedding:0.6b`.

## Commands and observed results

| Command | Observed |
|---|---|
| `uv run python scripts/probe_live_model.py` | `7/7 checks passed`; model `qwen2.5:7b`; latency 10,930 ms; eval_count 96; deterministic BLOCK guards for missing evidence and human approval passed |
| `uv run python scripts/run_live_workflow.py` | `status: passed`; total 15,470 ms; plan-reviewer 8,372 ms; evidence-auditor 4,197 ms (detected missing criterion); pass-auditor 2,847 ms; decisions `PASS` / `BLOCK` / `BLOCK` / `PASS` |
| `uv run pytest -m live evals/test_live.py -q` | `2 passed in 23.92s` |
| `uv run pytest -q` | default gate deselected the 2 live tests; **171 passed, 2 deselected** |
| `ollama ps` while loaded | `qwen2.5:7b`, 5.4 GB, `28%/72% CPU/GPU`, context 4096 |

## Role boundaries

- **plan-reviewer:** returns strict JSON `summary`, `risks`, `verification_focus`, `proceed`; cannot alter playbook or evidence contract.
- **evidence-auditor:** advisory JSON `summary`, `missing_evidence`, `policy_preserved`; cannot override the deterministic `PASS`/`BLOCK` decision.
- **Human gates:** remain deterministic; missing approval still blocks.
- **Outputs:** live records are written under ignored `results/live/`; only small summary records are retained under `results/sample/`.

## Limits

- Local-only; cloud providers and cloud credentials are not used.
- Structured output is validated deterministically; model prose quality is advisory and not gated.
