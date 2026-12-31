# Input Requirements — pstack Workflow Gate POC

- **Source:** [24 条原则、22 套流程 pstack 入门指南](https://mp.weixin.qq.com/s/wTnBP4J319d_IcePF8A0Wg), author `薛定谔爱编程`.
- **Retrieval date:** 2026-12-31.
- **Access result:** VERIFIED. The page was fetched with a mobile WeChat user agent after the default client received an environment-verification page. The article is image-card-led: its six cards are images, while the title, summary metadata, and card list are text. Card OCR was not run.
- **Supporting upstream source:** [backnotprop/pstack](https://github.com/backnotprop/pstack) at commit `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44` (mirror of `cursor/plugins/pstack`), fetched 2026-12-31. The upstream tree confirms 24 principle directories, 22 playbook files, 60 skill directories, and 2 agent files.

## Goal and users

The article argues that AI coding quality depends less on a stronger model and more on organizing work as a repeatable, controllable, verifiable workflow. It describes pstack as **24 principles, 22 playbooks, 60 skills, and 2 subagents**: principles decide, playbooks organize, skills execute, and subagents collaborate. The user supplies the goal, done criteria, and real constraints; the agent matches a playbook, decomposes work, selects skills, and verifies results.

- **Primary users:** developers and reviewers who want a small local demonstration of the pstack operating contract.
- **Primary demo path:** submit a goal and done criteria, receive a routed playbook plan and evidence contract, then submit completion evidence and receive a strict `PASS` or `BLOCK` verdict.
- **POC interpretation:** this is a deterministic, local *workflow planner and completion verifier* grounded in the linked article and pinned upstream catalog. It does not run an LLM or execute the planned development commands.

## Functional requirements

| ID | Requirement | Source |
|---|---|---|
| FR-01 | The POC shall load and validate a local catalog with exactly 24 principles, 22 playbooks, 60 skills, and 2 subagents, preserve article/upstream provenance, and reject missing, duplicate, unknown, or miscounted entries. | Article title and summary; upstream `skills/`, `skills/poteto-mode/playbooks/`, `agents/` |
| FR-02 | The POC shall require a non-empty goal and at least one non-empty done criterion. Missing, malformed, unknown-playbook, unmatched, or tied-routing inputs shall return `CLARIFY` with specific reasons and shall not produce a plan. | Article: user provides task goal, completion criteria, and real constraints; agent handles matching |
| FR-03 | The POC shall deterministically route a request to one of the 22 playbooks using cataloged trigger phrases, expose the matched triggers, and support an explicit valid playbook override. | Article: workflow matching and 22 processes; upstream `skills/poteto-mode/SKILL.md` playbook index |
| FR-04 | A successful `PLAN` shall include the normalized goal, done criteria, constraints, selected playbook/checkpoints, relevant principles, skills, subagent, human-gate requirement, and one verification requirement per done criterion. | Article: principles decide, playbooks organize, skills execute, subagents collaborate, results are verified |
| FR-05 | A verification request shall return `PASS` only when every done criterion has at least one complete evidence entry with a non-empty command, `exit_code == 0`, and non-empty artifact reference, and no failing or malformed evidence for that criterion. Otherwise it shall return `BLOCK` with per-criterion reasons. | Article: AI should deliver verified results, not merely declare completion; principle `prove-it-works` |
| FR-06 | When the routed playbook is marked as requiring a human gate, verification shall require `completion.human_approved == true`; missing approval shall produce `BLOCK`. | Article: controllable workflow; upstream playbooks pause for irreversible actions; `INFERRED` exact gated set |
| FR-07 | Planning and verification shall be read-only: the POC shall not execute commands, modify worktrees, merge code, send messages, or perform external side effects. Plans shall report an empty `side_effects` list. | Article: workflow orchestration; POC safety boundary `INFERRED` |
| FR-08 | Runtime behavior shall be deterministic and local-only, expose observed catalog/runtime metadata, and produce a JSON run export suitable for regression comparison. | Stack constraint: Python + uv, local-only; template gate/regression contract |

## Non-functional requirements and constraints

- **NFR-01:** Python `>=3.12` managed by `uv` with a committed `uv.lock`; runtime dependencies are standard library only.
- **NFR-02:** Default tests, target probe, one-command gate, and regression compare run offline with no model runtime, network, or cloud credentials.
- **NFR-03:** Fixtures are synthetic. No secrets, tokens, private URLs, or real personal data.
- **NFR-04:** Every documented environment option is read, enforced, and tested; unsupported modes fail clearly.
- **NFR-05:** Evidence scope is Level A gate only. Only observed commands and outcomes are reported; unexecuted/hosted items are `NOT VERIFIED`.
- **NFR-06:** The verifier validates structured evidence attestations. It does not re-execute the cited commands or independently authenticate artifact contents; this limitation is documented in README and evidence.

## Interfaces and data

- **CLI:** `uv run python -m pstack_poc <catalog|plan|verify|run> [--request PATH]` (JSON output).
- **Programmatic entry point:** `pstack_poc.app.run_target(request, *, fault=None, mode=None) -> TargetOutput`.
- **Catalog fixture:** `data/pstack_catalog.json` (synthetic/condensed metadata derived from the pinned upstream catalog).
- **Example requests:** synthetic JSON files under `data/examples/`.
- **Run record:** JSON export with run ID, timestamp, mode, fault, scenario rows, and pass/fail summary; consumed by `scripts/compare_runs.py`.
- **Decisions:** `CATALOG`, `PLAN`, `CLARIFY`, `PASS`, `BLOCK` (plus `WRONG` only under the opt-in negative-control fault).
- **CLI exits:** `0` for `CATALOG`/`PLAN`/`PASS`; `2` for `CLARIFY`; `3` for `BLOCK`; `1` for unreadable input, invalid config/mode, or catalog integrity failure.

## Acceptance criteria

- `catalog` reports exact counts 24/22/60/2 and `valid: true`; tampered catalogs fail tests.
- Every one of the 22 playbooks is reached by an unambiguous probe request.
- All scenarios `S1`–`S11` pass and map to FRs.
- `uv run pytest -q` exits `0`; `uv run python scripts/probe_target.py` exits `0`.
- `RESULTS_DIR=results/final bash scripts/run_evals.sh` exits `0` and ends with exactly `== all demo gates passed ==`.
- Regression compare exits `1` for the injected fault candidate and `0` for the reverted candidate.
- Unverified completion, failing evidence, missing evidence, and missing human approval all return `BLOCK`; fully evidenced completion returns `PASS`.

## Out of scope for the default deterministic gate

- Cloud LLM APIs, cloud keys, external target websites, or real customer data.
- Executing the plan, editing target repositories, or performing Git operations from the core app.
- Authenticating evidence artifacts or re-running evidence commands.
- Reproducing the full text of all 60 upstream skills or OCR of the six article cards.
- Hosted execution of live-model, media, Promptfoo, MCP, or wiki layers.

## Approved add-on layers (added after the initial Level A build)

The user subsequently approved adding: **Level B** real local UI + Playwright E2E + Allure, walkthrough video/GIF, local Ollama live review, Promptfoo local eval, local MCP server, and GitNexus wiki docs. These layers remain optional/separate from the default model-free gate and keep all original deterministic invariants. CodeGraph/GitNexus MCP configurations are installed; interactive agent MCP sessions remain **NOT VERIFIED**.

## Assumptions and inferred decisions

- `INFERRED`: The article's "22 套流程" corresponds to the 22 upstream `poteto-mode` playbooks.
- `INFERRED`: "Verified results" is implemented as a deterministic evidence gate requiring command, exit code, and artifact reference for every done criterion.
- `INFERRED`: Human gates are attached to the playbooks whose upstream instructions merge code, hand off controlled PRs, or delete worktrees: `shipping`, `autopilot-full`, `autopilot-stack`, and `worktree-cleanup`.
- `INFERRED`: Evidence is accepted as a local structured attestation and is not re-executed; this keeps the Level A gate deterministic and side-effect free.
- `INFERRED`: Routing uses explicit phrase triggers plus a valid manual override; ties are clarified instead of guessed.

## Conflicts, gaps, and blocking questions

- No blocking question remains. The linked page's detailed six cards are images and were not OCRed; the relevant headline counts and concepts are confirmed by visible page metadata and the pinned upstream repository.
- The upstream catalog names model roles and Cursor features that are intentionally not used by this local-only POC; they are outside scope rather than unresolved requirements.
