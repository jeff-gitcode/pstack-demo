# Verification Matrix

| Layer | Applicable? | Implementation | Observed verification | Status |
|---|---|---|---|---|
| Offline tests | Yes | `tests/`, `evals/` | `171 passed, 2 deselected` | VERIFIED |
| Deterministic scenarios | Yes | `evals/test_e2e.py`, `evals/scenarios.py` | 11 scenarios + 3 negative controls pass | VERIFIED |
| Target probe | Yes | `scripts/probe_target.py` | `32/32 checks passed` | VERIFIED |
| One-command gate | Yes | `scripts/run_evals.sh` | exit `0`; exact marker; suite `11/11` | VERIFIED |
| Regression compare | Yes | `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py` | faulted exit `1` (11 regressions); reverted exit `0` | VERIFIED |
| Markdown validation | Yes | `scripts/validate_markdown.py`, gate step | 63 files passed | VERIFIED |
| UI dashboard | Yes | `ui/app.py`, `ui/index.html` | health, catalog, plan, verify, regression endpoints tested offline + browser | VERIFIED |
| Playwright E2E | Yes | `tests/e2e/dashboard.spec.ts`, `playwright.e2e.config.ts` | `4 passed (13.9s)`; 6 screenshots, 4 traces | VERIFIED |
| Allure reports | Yes | `scripts/generate_allure_report.mjs`, `scripts/verify_allure_report.mjs` | directory + single-file (2,632,425 bytes) browser-verified; Trace Viewer opened | VERIFIED |
| Video/GIF | Yes | `scripts/journey_video.py`, `scripts/verify_video.py` | 90.84s 1280×720 H.264/AAC; 12 captions; `16/16 checks`; GIF 3.8 MB; post-only passes | VERIFIED |
| Local live model | Yes | `src/pstack_poc/live.py`, probe/workflow scripts | probe `7/7`; workflow passed; marker-live tests `2 passed`; `qwen2.5:7b` CPU/GPU | VERIFIED |
| Promptfoo eval | Yes | `evals/promptfoo/`, `scripts/run_promptfoo_eval.mjs` | 5/5 passed, 0 failed/errors; 29s; 354 completion tokens; local provider | VERIFIED |
| Local MCP server | Yes | `src/pstack_poc/mcp_server.py`, `scripts/probe_mcp.py` | probe `10/10`; offline unit tests `5 passed` | VERIFIED |
| CodeGraph | Yes | CLI `1.6.4` | 60 files, 674 nodes, 1,561 edges; MCP config installed; index current | VERIFIED |
| GitNexus | Yes | Linux-native CLI `1.6.12`, MCP setup | 133 covered files, 1,136 nodes, 1,834 edges, 33 clusters, 46 flows; impact run verified | VERIFIED |
| GitNexus wiki | Yes | `gitnexus wiki` using local Ollama | `10 Markdown pages + HTML viewer generated (200.4s)` | `VERIFIED` |
| Source pack | Yes | `codeflow-demo` sync + hosted CI | `52958559825`, `52961175086` success; digest `f716dd202cd8` | VERIFIED |
| Evidence retention | Yes | `results/sample/`, `assets/user-journey.gif` | small sample evidence + 3.8 MB GIF retained; generated outputs ignored | VERIFIED |
| Hosted CI — current integrated change set | Yes | `.github/workflows/ci.yml` (`offline` + `e2e-allure`) | `run 52971062758 on code-bearing `cc89e12`: success (offline + e2e-allure)` | `VERIFIED` |
| Remote push | Yes | `origin https://github.com/jeff-gitcode/pstack-demo.git` | `run 52971062758 on code-bearing `cc89e12`: success (offline + e2e-allure)` | `run 52971062758 on code-bearing `cc89e12`: success (offline + e2e-allure)_VALUE` |
| Evaluator/judge calibration (semantic) | No | Local Promptfoo structural assertions only | Not a model-quality calibration study | NOT APPLICABLE |
| Hosted live/media/live-model execution | No | Local-only optional layers | Not run on GitHub Actions | NOT VERIFIED |
| Article six-card OCR | Not executed | No OCR tooling installed | Card text not extracted | NOT VERIFIED |

## Fixture and secret check

- All fixtures and evidence are synthetic; no secrets, tokens, credentials, real PII, or external target sites are used.
- Ollama and CodeGraph/GitNexus endpoints are loopback-only; Promptfoo telemetry/sharing is disabled.
- Downloaded article HTML and upstream clone lived under `/tmp` and are not committed.

## Summary

All selected local layers are **VERIFIED**. The default Level A gate remains model-free and offline. Optional hosted execution (live model, video, Promptfoo, wiki) remains local-only; current hosted CI covers offline tests + browser E2E/Allure. Article OCR and semantic Promptfoo calibration are not performed.
