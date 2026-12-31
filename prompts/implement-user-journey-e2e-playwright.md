# Reusable Prompt — Implement Real Playwright User Journeys and Report Evidence

Use this prompt to implement the E2E journeys planned for a real UI/entry surface. Do not use it to fabricate a UI or mock target behavior.

## Copy-paste prompt

```text
Use jeff-explore-code-skill to implement the real Playwright E2E journeys and report evidence for this repository.

INPUTS
- Repository: <REPO_PATH_OR_URL>
- Journey/acceptance plan: <docs/user-journey-e2e-plan.md | UJ/AC files>
- Real UI/entry start command and URL/port: <COMMAND_AND_URL>
- E2E output paths: <tests/e2e/ | results/ | report dir>
- Evidence scope: <+ real UI/E2E/report | + video/GIF>

IMPLEMENTATION
1. Inspect the real UI/controls and existing E2E/test setup before editing.
2. Add/update a session fixture: start the real UI on a dedicated port, health-check it, isolate browser context per test, and prepare any regression fixtures via real commands.
3. Implement one real journey per test using meaningful selectors/roles and visible outcomes; every button/action must invoke real backend/subprocess behavior. No mocked target responses in gated tests.
4. Capture PNG screenshots at meaningful steps and a Playwright trace per test; attach them to the evidence report (for Allure use MIME application/vnd.allure.playwright-trace).
5. Run the exact E2E command, generate/verify the report in a real browser, and verify trace/screenshot attachments. Record actual pass counts, durations, failures, and paths.
6. If no real UI or required browser is available, stop and report the blocker; never claim E2E passed. Mark unexecuted items NOT VERIFIED.
7. Update docs/evidence.md, docs/verification.md, docs/test-matrix/traceability.md, and README with observed results only.
```
