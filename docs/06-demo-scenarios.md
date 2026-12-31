# 06 — Demo Scenarios

## Deterministic Level A scenarios (11)

| ID | Demo | Expected |
|---|---|---|
| S1 | Feature plan | PLAN / feature |
| S2 | Bug-fix plan | PLAN / bug-fix |
| S3 | Investigation plan | PLAN / investigation |
| S4 | Worktree cleanup plan | PLAN / human gate required |
| S5 | Missing criteria | CLARIFY |
| S6 | Complete evidence | PASS |
| S7 | Missing evidence | BLOCK |
| S8 | Failing evidence | BLOCK |
| S9 | Missing human approval | BLOCK |
| S10 | Approved gated completion | PASS |
| S11 | Catalog | CATALOG 24/22/60/2 |

## Browser E2E scenarios (4)

| ID | Journey | Expected |
|---|---|---|
| UJ-E2E-01 | Catalog + probe | 24/22/60/2; probe 32/32 |
| UJ-E2E-02 | Plan form | PLAN / feature |
| UJ-E2E-03 | Verify form | PASS then BLOCK |
| UJ-E2E-04 | Regression | faulted YES, reverted YES |

## Optional demonstrations

- **Video/GIF:** 5 chapters, 90.84s MP4, 12 captions, 3.8 MB GIF.
- **Live model:** local `qwen2.5:7b` plan-review + evidence audit, deterministic gates preserved.
- **Promptfoo:** 5/5 local-provider plan-review cases.
- **MCP:** initialize/tools/list/catalog/plan/verify through stdio JSON-RPC.
- **Code intelligence:** CodeGraph 60/674/1561; GitNexus 133/1136/1834 + wiki.
