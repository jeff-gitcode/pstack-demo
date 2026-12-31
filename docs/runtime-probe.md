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
| Markdown validation | `uv run python scripts/validate_markdown.py` | `markdown validation: 37 files passed` | `0` |

The target is deterministic standard-library Python: no model runtime, evaluator/judge calibration, GPU/CPU residency concern, network service, or rejected model candidate applies. Failure modes observed are `CLARIFY` for incomplete/ambiguous requests, `BLOCK` for incomplete/failing evidence or missing approval, and exit `1` for unreadable/invalid config/catalog/request files.

Full command evidence: [`docs/evidence.md`](evidence.md).
