# Runtime Probe

Observed on 2026-12-31 in the local environment.

## Pre-implementation environment record

| Probe | Command | Observed result |
|---|---|---|
| Python | `python3 --version` | `Python 3.14.4`; exit `0` |
| uv | `uv --version` | `uv 0.11.7 (x86_64-unknown-linux-gnu)`; exit `0` |
| Git baseline | `git rev-parse HEAD` after hygiene commit | `d8fe8d4...`; exit `0` |
| Article fetch | mobile-UA `curl` to WeChat URL | HTTP 200; title `24 条原则、22 套流程 pstack 入门指南`; exit `0` |
| Upstream catalog | shallow clone of `backnotprop/pstack` | commit `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`; counts 24/22/60/2 |
| OCR tooling | `command -v tesseract`; Python import checks | Not installed; card OCR not executed (**NOT VERIFIED**) |

## Application runtime probe after implementation

| Probe | Command | Observed result | Exit |
|---|---|---|---|
| Dependency sync | `uv sync --frozen` | 7 resolved, 6 installed; package built | `0` |
| Target probe | `uv run python scripts/probe_target.py` | `target probe: 32/32 checks passed` | `0` |
| Catalog load | `uv run python -m pstack_poc catalog` | `CATALOG`; 24/22/60/2 valid | `0` |
| Plan latency/behavior | `uv run python -m pstack_poc plan --request data/examples/feature_plan.json` | `PLAN`; `feature`; 5 principles; 5 skills; 2 criteria | `0` |
| Verification pass | `uv run python -m pstack_poc verify --request data/examples/verified_completion.json` | `PASS`; 2 criteria verified | `0` |
| Verification block | `uv run python -m pstack_poc verify --request data/examples/unverified_completion.json` | `BLOCK`; `missing_evidence` | `3` |
| Markdown validation | `uv run python scripts/validate_markdown.py` | `markdown validation: 38 files passed` | `0` |
| CodeGraph index/sync/status | `codegraph init --local-only -y .`; `codegraph sync .`; `codegraph status .` | 37 files, 381 nodes, 955 edges; `Index is up to date` | `0` |
| CodeGraph explore | `codegraph explore "run_target build_plan verify_completion route_playbook" -p .` | Flow `run_target → verify_completion → build_plan → route_playbook`; 17 symbols across 4 files | `0` |
| GitNexus status | `gitnexus status` | `Repository not indexed` | `0` |
| GitNexus analyze | `gitnexus analyze .`; bounded retry `--index-only --skip-skills --no-stats --workers 2` | No index created; attempts exceeded 120s / 140s (`exit 124`) | timeout |
| Starter pack sync check | `uv run python scripts/sync_plugin_template.py --check` (in `codeflow-demo`) | 45 template files + 6 prompts; digest `f716dd202cd8` | `0` |
| Hosted CI — pstack push | `gh run view 52958587572 --repo jeff-gitcode/pstack-demo` | `success` on `326aa14`; all 11 steps passed | `0` |
| Hosted CI — pstack docs dispatch | `gh run view 52959788758 --repo jeff-gitcode/pstack-demo` | `success` on `a336a4f`; all 11 steps passed | `0` |
| Hosted CI — source pack | `gh run view 52958559825 --repo jeff-gitcode/codeflow-demo`; `gh run view 52961175086 --repo jeff-gitcode/codeflow-demo` | `success` on `3528d5f` and `efd9266`; `offline` + `deterministic-gate` passed; `live-smoke` skipped | `0` |

The target is deterministic standard-library Python: no model runtime, evaluator/judge calibration, GPU/CPU residency concern, network service, or rejected model candidate applies. Failure modes observed are `CLARIFY` for incomplete/ambiguous requests, `BLOCK` for incomplete/failing evidence or missing approval, and exit `1` for unreadable/invalid config/catalog/request files.

Full command evidence: [`docs/evidence.md`](evidence.md).
