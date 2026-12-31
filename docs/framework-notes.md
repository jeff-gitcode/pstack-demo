# Framework and Dependency Notes

## Observed framework behavior

- **Runtime:** Python 3.14.4 is available; `.python-version` pins `3.14`, while `pyproject.toml` accepts `>=3.12`.
- **Package manager:** uv 0.11.7 is installed. `uv_build` is available for the build backend; the POC uses a `src/` layout.
- **Tests:** pytest is the only dev dependency. `addopts = "-m 'not e2e and not live'"` keeps default tests offline and side-effect free.
- **No model framework:** the target is deterministic; semantic evaluators, judges, trajectories, and model calibration are not applicable.

## Verified source behavior from upstream

At pstack commit `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`:

- `find skills -mindepth 1 -maxdepth 1 -type d | wc -l` => `60`.
- `find skills -maxdepth 2 -type d -name 'principle-*' | wc -l` => `24`.
- `find skills/poteto-mode/playbooks -maxdepth 1 -type f | wc -l` => `22`.
- `find agents -maxdepth 1 -type f | wc -l` => `2` (`poteto-agent.md`, `comment-sicko.md`).
- `skills/poteto-mode/SKILL.md` defines the playbook list and the four-layer rule: principles decide, playbooks organize, skills execute, subagents collaborate.

## Design consequences

- Routing and playbook metadata are data, not sprawling conditionals (`Model the Domain`).
- External JSON is parsed and validated at the boundary; internal functions trust typed data (`Boundary Discipline`).
- The gate is rule-based, deterministic, and model-free; no calibration thresholds are required.
- The verifier checks evidence structure and status only; it does not execute or authenticate commands. This is a documented limitation, not a mock of execution.
