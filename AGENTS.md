# Repository Instructions

- Build and run this POC locally with Python and `uv`; no cloud services or credentials.
- Keep the deterministic Level A gate model-free and offline.
- Run `uv run pytest -q`, `uv run python scripts/probe_target.py`, and `RESULTS_DIR=results/final bash scripts/run_evals.sh` before claiming completion.
- Record only observed command results. Mark unexecuted or hosted-only items `NOT VERIFIED`.
- Keep synthetic fixtures in `data/`; never add secrets, tokens, or real personal data.
- Generated `results/final/` and `results/regression-demo/` outputs stay local; commit only small inspectable evidence under `results/sample/`.
- CodeGraph index (`codegraph status .` / `codegraph sync .`) lives under ignored `.codegraph-wsl/`; run it for call-path changes. GitNexus analysis is currently `NOT VERIFIED` because `gitnexus analyze` timed out without an index.
- Source pack provenance is recorded in `docs/build-contract.md`; the installed skill links to the canonical `codeflow-demo` pack (six prompts, manifest digest recorded).
- CI workflow must keep explicit offline-test, probe, gate, and regression steps; hosted CI is verified for code-bearing commit `326aa14` in push run `52958587572` and docs commit `a336a4f` in manual-dispatch run `52959788758`. Documentation-only commits are excluded by workflow path filters; code-bearing pushes trigger CI, and `workflow_dispatch` can run it on demand.
