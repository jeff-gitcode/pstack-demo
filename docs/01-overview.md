# 01 — Overview

This POC turns the linked pstack article into a small executable contract:

- **Catalog:** exactly 24 principles, 22 playbooks, 60 skills, and 2 subagents, traced to the article and upstream commit `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`.
- **Plan:** a goal and done criteria route to one playbook and produce principles, skills, a subagent, checkpoints, human-gate status, and one evidence requirement per criterion.
- **Verify:** completion returns `PASS` only when every criterion has complete zero-exit evidence and required approval; otherwise it returns `BLOCK`.
- **Harness:** 152 offline tests, a 32-check probe, an 11-scenario suite, one-command gate, and regression compare.

Read [`docs/input-requirements.md`](input-requirements.md) for the source contract and [`README.md`](../README.md) for observed results. Scope is Level A, local-only, deterministic, and read-only. A later backfill added 7 committed sample-evidence files under `results/sample/`, full CI gate/regression steps, three adopted prompts, verified CodeGraph CLI evidence, and a recorded GitNexus timeout (`NOT VERIFIED`).
