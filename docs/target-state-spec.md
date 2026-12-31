# Target-State Specification

## Behavior

`run_target(request, fault=None, mode=None) -> TargetOutput` dispatches three actions:

1. **`catalog`** validates `data/pstack_catalog.json` and returns counts `24/22/60/2`, provenance, valid references, and deterministic execution metadata.
2. **`plan`** validates goal/done criteria, routes to one of 22 playbooks (or accepts a valid override), and returns a plan with playbook checkpoints, principles, skills, subagent, human-gate status, ordered steps, and a per-criterion evidence contract.
3. **`verify`** builds the same plan and checks the completion packet. It returns `PASS` only when every criterion has valid zero-exit evidence and any required human gate is approved; otherwise `BLOCK` lists concrete gaps.

## Request contract

```json
{
  "action": "plan | verify | catalog (optional)",
  "goal": "non-empty string",
  "done_criteria": ["non-empty string"],
  "constraints": ["optional string"],
  "playbook": "optional valid playbook id",
  "completion": {
    "claimed_done": true,
    "human_approved": false,
    "evidence": [
      {"criterion": "matches a done criterion", "command": "observed command", "exit_code": 0, "artifact": "path or reference"}
    ]
  }
}
```

`completion` presence implies `verify` when `action` is absent.

## Decision rules

| Condition | Decision |
|---|---|
| Catalog counts/references valid | `CATALOG` |
| Missing/empty goal or done criteria; malformed fields | `CLARIFY` |
| Unknown playbook override | `CLARIFY` |
| No trigger match or tied top-scoring playbooks | `CLARIFY` |
| Valid plan | `PLAN` |
| Verification all criteria verified and human gate satisfied | `PASS` |
| Missing/failing/malformed evidence, `claimed_done=false`, or missing required approval | `BLOCK` |

## Non-goals

- No execution of planned or cited commands.
- No artifact content authentication.
- No model calls, network requests, persistence, auth, or UI.
- No attempt to reproduce all upstream skill prose.

## Determinism and failure behavior

- Same catalog + request + fault/mode => same decision and data ordering (run IDs/timestamps only in exported run records).
- Unknown mode or fault raises `ValueError`; CLI maps to exit `1`.
- Catalog integrity failure raises a domain error; CLI reports it and exits `1`.
