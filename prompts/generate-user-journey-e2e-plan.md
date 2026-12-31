# Reusable Prompt — Generate User-Journey, Acceptance-Criteria, and E2E Plan

Use this prompt when a POC has (or will have) a real UI/entry surface and needs a human-reviewable journey → acceptance-criteria → E2E plan.

## Copy-paste prompt

```text
Use jeff-explore-code-skill to generate or update the user-journey, acceptance-criteria, and real E2E plan for this repository.

INPUTS
- Repository: <REPO_PATH_OR_URL>
- UI/entry surface: <e.g. local web UI URL/start command | CLI/API entry | script>
- Existing entry points, tests, scripts, docs: <paths>
- Evidence scope: <Level A gate-only | + real UI/E2E/report | + video/GIF>
- Output files:
  - docs/user-journey-e2e-plan.md
  - docs/user-journeys/UJ-*.md (if dedicated journey docs requested)
  - docs/acceptance-criteria/UJ-*.md (if requested)
  - docs/test-matrix/traceability.md (if requested)

METHOD
1. Inspect the real UI/entry surface and commands before writing; identify actors, preconditions, real controls/subprocesses, success signals, failure/recovery paths, and evidence artifacts.
2. Define 4–8 journeys with IDs (UJ-001…), goal, actor, entry surface, steps using exact commands/actions, expected observable results, and evidence paths.
3. Write Given/When/Then acceptance criteria per journey; map each criterion to a real journey step, test (Playwright or unit/API), and evidence artifact.
4. Specify the Playwright E2E plan: session fixture/startup/health check, dedicated port, fresh context per test, real backend/subprocess calls, screenshots at meaningful steps, Playwright trace per test, report/Allure attachment expectations.
5. Include negative/guard/error paths and explicit NOT APPLICABLE/NOT VERIFIED statements for unexecuted or unavailable surfaces.
6. Do not invent UI controls, test results, screenshots, durations, or report status. Do not modify source code while planning.
7. Output the plan and report evidence limits and open decisions.
```
