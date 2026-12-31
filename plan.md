# pstack Usage Plan — Generate Projects, Features, Bug Fixes, and Refactors

This is the practical operating guide for using pstack with this POC. Use two separate roles:

- **Upstream pstack inside a coding agent** does the work: it reads the repository, selects a playbook, writes code, and runs checks.
- **This POC** is the control plane: it selects and validates the playbook contract, defines required evidence, and returns `PASS` or `BLOCK`.

```text
Goal + checkable done criteria + real constraints
        ↓
This POC: plan → playbook + evidence contract
        ↓
Coding agent with pstack: execute the selected playbook
        ↓
Agent runs real commands and produces artifacts
        ↓
This POC: verify → PASS or BLOCK
        ↓
Human approval for irreversible actions
        ↓
Commit / push / publish with observed evidence
```

This POC does **not** write code by itself. Its live Ollama layer is advisory and never overrides deterministic `PASS`/`BLOCK`.

## 1. Install and enable pstack in the coding agent

For a harness supported by upstream pstack:

```bash
npx skills add backnotprop/pstack
```

In the agent session:

```text
/setup-pstack
/poteto-mode <task>
```

Use `/poteto-mode` so the agent performs workflow matching, selects the playbook, and routes to the required skills. You supply the goal, the way to check completion, and the real constraints.

## 2. Standard operating loop

1. **Frame the task** as a goal, 2–5 observable done criteria, and real constraints.
2. **Route with this POC** using `python -m pstack_poc plan`.
3. **Inspect the chosen playbook** and override only if routing is wrong.
4. **Execute with pstack** in the coding agent using the selected playbook and checkpoints.
5. **Require real evidence** for every criterion: command, exit code, artifact.
6. **Verify with this POC** using `python -m pstack_poc verify`.
7. **Resolve every BLOCK gap**, re-run the real checks, and verify again.
8. **Obtain human approval** for irreversible or gated actions.
9. **Commit/push** and record observed results; never claim a hosted/live run that was not observed.

## 3. Choose the right playbook

| Task | Playbook | Primary proof |
|---|---|---|
| New project / multi-step build | `multi-phase-plan`, then `prototype` or `feature` per phase | Phase exit checks, quick start, core workflow tests, working docs |
| New feature | `feature` | Traced subsystem, designed shape, behavior tests on real surface |
| Bug fix | `bug-fix` | Reproduction on matching surface, root cause evidence, repro fails before / passes after |
| Refactor | `refactoring` | Characterization test or equivalence proof before and after; behavior unchanged |
| Performance problem | `perf-issue` | Baseline measurement, bottleneck trace, post-fix comparison |
| Sustained metric improvement | `hillclimb` | Checkable metric target, measured iterations, accepted/rejected wins |
| Investigation | `investigation` | Read-only answer cited to files, history, and commands |
| Design uncertainty | `prototype` | Throwaway variants compared; decision and evidence recorded |
| Visual migration/parity | `visual-parity` | Baseline harness and pixel/image diff per component |
| Authoring/editing a skill | `authoring-a-skill` | Structural validation; only decision-changing instructions retained |
| Prompt/skill evaluation | `eval` | Preregistered checks, blinded runs, repeatable comparison evidence |
| Independent PR verification/shipping | `shipping` | Independent verdict per PR, verified contiguous run, human gate |
| Long unattended task | `autonomous-run` | Checkable exit predicate, iteration trail, no plateau stop |
| Overnight PR orchestration | `autopilot-full` / `autopilot-stack` | Operator gates, independent verification, explicit merge/handoff boundary |
| Runtime or trace forensics | `runtime-forensics` / `trace-forensics` | Captured signal/artifact and cited source mapping |
| Resume prior work | `session-pickup` | Prior trail read, landed/pending diff, claims verified on artifact |
| Cleanup/pause/PR | `worktree-cleanup`, `pause-safely`, `opening-a-pr` | Audit evidence, explicit state, human approval where irreversible |

Do not start with `autonomous-run` or `autopilot-full`. Use them only after the basic plan → execute → verify loop is trusted in the repository.

## 4. Write a contract, not a wish

Provide:

- **Goal:** one concrete outcome.
- **Done criteria:** observable checks, preferably runnable commands or clearly inspectable behavior.
- **Constraints:** stack, files, compatibility, runtime/dependency limits, safety boundaries.
- **Approval boundary:** which actions require a human.

Good criteria examples:

- `uv run pytest -q exits 0`
- `CSV export returns exactly the documented columns for sample rows`
- `the reproduction fails before the fix and passes after`
- `Playwright journey UJ-export passes`
- `p95 latency is below 200 ms on the local fixture`
- `no new runtime dependency is added`

Weak criteria (avoid):

- “code is clean”
- “works properly”
- “tests pass” without naming the command
- “performance is better” without a baseline and threshold

## 5. Route with this POC

Create `request.json`:

```json
{
  "goal": "Add CSV export to the report list",
  "done_criteria": [
    "uv run pytest -q exits 0",
    "CSV export returns the documented columns for the sample report",
    "Playwright journey UJ-export passes"
  ],
  "constraints": [
    "local-only",
    "no new runtime dependencies",
    "existing report-list behavior unchanged"
  ]
}
```

Run:

```bash
uv run python -m pstack_poc plan --request request.json
```

Read the returned fields:

- `playbook.id` and `playbook.matched_triggers`
- `principles` and `skills`
- `subagent`
- `human_gate.required`
- `steps`
- `verification_contract.criteria`

If routing is wrong, set an explicit override in the request:

```json
"playbook": "refactoring"
```

The dashboard is equivalent:

```bash
uv run python ui/app.py
# open http://127.0.0.1:8765
```

## 6. Prompt templates for the coding agent

### 6.1 New project

```text
/poteto-mode Build a new <project type> in <repo>.

Goal: <what a user can do when the project is finished>
Done when:
- <quick-start command> exits 0
- <core workflow test command> exits 0
- <required artifact or endpoint behavior exists>

Constraints:
- <language/runtime/package limits>
- local-only, no cloud credentials
- <files or conventions to preserve>

Use the multi-phase-plan playbook. Prototype any uncertain design decision
before committing to it. Keep every phase a verifiable unit: implement one
phase, run its check, then continue. Prove one end-to-end path before adding
breadth. For each phase use feature or refactoring as appropriate.
```

### 6.2 Feature

```text
/poteto-mode Add <feature> to <repo>.

Goal: <observable outcome>
Done when:
- <command/check 1>
- <command/check 2>
- <behavior check on the real surface>

Constraints:
- <stack, compatibility, dependency, safety limits>

First trace the affected subsystem and name the data shape. Plan before editing.
Use architect when the change crosses a function boundary. Implement the smallest
change that satisfies the contract. Run the checks on the matching surface and
show actual command outputs and artifact paths. Do not declare done without evidence.
```

### 6.3 Bug fix

```text
/poteto-mode Fix this bug in <repo>.

Symptom: <what happens>
Reproduction: <exact command/input/environment>
Expected: <observable behavior>

Done when:
- the reproduction fails before the fix
- the reproduction passes after the fix
- <regression command> exits 0

Constraints:
- <compatibility and scope limits>

Reproduce on the matching surface first. Find the root cause with runtime evidence.
Ship only the smallest change the evidence justifies. Do not guess. Keep the failing
repro before the fix in history when practical. Verify on the same surface.
```

### 6.4 Refactor

```text
/poteto-mode Refactor <area> in <repo> without changing behavior.

Done when:
- <characterization or equivalence check> passes before and after
- <public contract test command> exits 0
- reader load decreases without adding compatibility layers

Constraints:
- no new feature in this task
- preserve public behavior and supported inputs

Pin current behavior first. Name the target shape. Subtract dead code and redundant
validators before adding structure. Move in small behavior-preserving units and
verify each unit before the next.
```

### 6.5 Performance

```text
/poteto-mode Improve <metric> for <workload> in <repo>.

Baseline: <command and measured number>
Target: <threshold or percentage>
Done when:
- baseline and post-fix measurements use the same command and fixture
- post-fix <metric> meets <target>
- <regression command> exits 0

Capture a baseline and trace first. Change one measured bottleneck at a time.
Keep only measured wins; revert hypotheses that do not move the metric.
Explain the limiter and the measurement noise.
```

### 6.6 Investigation

```text
/poteto-mode Investigate <question> in <repo>.

Done when:
- the answer cites exact files, symbols, and relevant history
- the conclusion distinguishes observed evidence from inference
- no files are changed

This is read-only. Trace entry points, call paths, data flow, and tests before answering.
```

### 6.7 Prototype / design fork

```text
/poteto-mode Prototype the decision between <option A> and <option B>.

Done when:
- throwaway variants exist in an isolated scratch area
- the matching surface is exercised and observed
- tradeoffs and a recommendation are recorded

Do not treat prototype code as production code. Hand the chosen direction to feature
or architect for the real build.
```

### 6.8 Skill or prompt change

```text
/poteto-mode Update <skill/prompt> to fix <observed failure>.

Done when:
- structural validation passes
- <eval commands> pass against labelled good/bad cases
- the instruction changes a decision rather than adding prose

Keep only instructions that change behavior. Remove dead guidance. Test the skill on
representative tasks and record the observed comparison.
```

## 7. Execute with pstack discipline

- **Plan first:** trace the subsystem, name the data shape, and write the smallest work sequence.
- **Use `architect`** when the change crosses a function boundary; use `swarm` for independent review/fan-out.
- **Work in verifiable units:** one change → one check → next change.
- **Use `tdd`** for behavior: assert user-observable results, not implementation details.
- **Use `unslop` / `no-comments` / `technical-writing`** for code and docs cleanup.
- **Use `prove-it-works`:** run the real artifact; “it compiles” and self-report are not evidence.
- **Use `fix-root-causes`:** trace symptoms to the first wrong decision.
- **Keep scope small:** `laziness-protocol`, `subtract-before-you-add`, `boundary-discipline`, `type-system-discipline`.
- **Protect context:** summarize large artifacts; route bulk work to subagents.
- **Do not mutate shared state concurrently:** `separate-before-serializing-shared-state`.

## 8. Verify with this POC

Build a completion packet from **observed** outputs:

```json
{
  "goal": "Add CSV export to the report list",
  "done_criteria": [
    "uv run pytest -q exits 0",
    "CSV export returns the documented columns for the sample report",
    "Playwright journey UJ-export passes"
  ],
  "constraints": ["local-only", "no new runtime dependencies"],
  "completion": {
    "claimed_done": true,
    "human_approved": false,
    "evidence": [
      {
        "criterion": "uv run pytest -q exits 0",
        "command": "uv run pytest -q",
        "exit_code": 0,
        "artifact": "results/final/run_export.json"
      },
      {
        "criterion": "CSV export returns the documented columns for the sample report",
        "command": "uv run python -m pstack_poc plan --request data/examples/feature_plan.json",
        "exit_code": 0,
        "artifact": "results/final/feature-plan.json"
      }
    ]
  }
}
```

Run:

```bash
uv run python -m pstack_poc verify --request completion.json
```

- `PASS` (exit `0`): every criterion has complete zero-exit evidence and any required gate is approved.
- `BLOCK` (exit `3`): inspect `verification.gaps` and fix the missing, failing, or malformed evidence.
- `CLARIFY` (exit `2`): fix the request shape, add criteria, or set a valid playbook.

Set `human_approved: true` only after a human has actually approved a gated action. For gated playbooks such as `shipping`, `autopilot-full`, `autopilot-stack`, and `worktree-cleanup`, the verifier blocks until approval is explicit.

## 9. Human gates and autonomy

Proceed without asking on reversible work. Pause for human approval on irreversible or externally visible actions:

- deleting data or worktrees
- merging or landing PRs
- production deploys
- force-pushing shared branches
- sending external messages
- changing security-sensitive policy or permissions

Record approval explicitly in the completion packet only after it happens.

## 10. Evidence and anti-patterns

### Required practice

- Record exact commands, exit codes, artifacts, and environment.
- Use real screenshots/traces for UI work; verify reports in a real browser.
- Use local-only models/tools; never add cloud keys silently.
- Keep generated outputs ignored; commit only small inspectable evidence and required previews.
- Re-run checks from the final tree before claiming done.
- Mark unrun, unavailable, or hosted-only items `NOT VERIFIED`.

### Avoid

- Treating an agent’s summary as proof.
- Fixing a bug without reproducing it.
- Refactoring without pinning behavior.
- Adding compatibility layers for internal APIs with no external users.
- Running `autopilot-*` before the deterministic gate is trusted.
- Letting the model that wrote code certify its own work.
- Letting optional layers (UI, video, live model, Promptfoo, MCP) weaken the default gate.
- Updating docs with invented counts, timing, run IDs, or screenshots.

## 11. When to use the optional layers in this POC

| Need | Command / path |
|---|---|
| Browser UI + screenshots + traces | `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e`; `npm run allure`; `npm run verify:allure` |
| Walkthrough for reviewers | `uv run python scripts/journey_video.py`; `uv run python scripts/verify_video.py`; `npm run video:post` |
| Advisory local model review | `uv run python scripts/probe_live_model.py`; `uv run python scripts/run_live_workflow.py`; `uv run pytest -m live evals/test_live.py -q` |
| Prompt/system-change eval | `npm run promptfoo` |
| Tool access for another agent | `uv run python -m pstack_poc.mcp_server`; `uv run python scripts/probe_mcp.py` |
| Structural/impact evidence | `codegraph index .`; `codegraph status .`; `gitnexus analyze . --index-only`; `gitnexus impact run_target --direction upstream` |
| Generated repository wiki | GitNexus wiki via local Ollama; retained at `docs/wiki/` |

Use Level B when the change has a real UI; use video only for review communication; use live model/Promptfoo as advisory evidence, never as a replacement for deterministic checks.

## 12. Completion checklist

- [ ] Goal, done criteria, and constraints are explicit.
- [ ] POC plan selected the intended playbook or a deliberate override.
- [ ] Agent executed the playbook in the target repository.
- [ ] Every criterion has real observed evidence.
- [ ] Verification returns `PASS`.
- [ ] Required human approvals are explicit.
- [ ] Default gate remains green.
- [ ] Evidence is retained or referenced honestly, with `NOT VERIFIED` where applicable.
- [ ] Final commit, push, and hosted CI state are reported from observed results.

## Limits

- This POC plans and verifies; the coding agent generates the implementation.
- Evidence verification checks structured attestations; it does not execute cited commands or authenticate artifacts by default.
- Live Ollama output is advisory; it cannot change deterministic `PASS`/`BLOCK` or bypass a human gate.
- GitNexus wiki pages under `docs/wiki/` are generated from the graph by a local model and are not authoritative requirements.
