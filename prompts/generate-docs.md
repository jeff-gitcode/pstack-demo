# Reusable Prompt — Generate Training Docs 01–11 from Repository Evidence

Use this prompt to generate or refresh the repository's training documentation set (`docs/01-overview.md` through `docs/11-quality-checklist.md`) from observed source, tests, commands, and evidence.

## Copy-paste prompt

```text
Use jeff-explore-code-skill to generate or update the training docs 01–11 for this repository.

INPUTS
- Repository: <REPO_PATH_OR_URL>
- Output directory: docs/
- Files to create/update:
  - docs/01-overview.md — purpose, scope, key capabilities, limits
  - docs/02-prerequisites.md — runtime/tooling requirements and verified versions
  - docs/03-architecture.md — concise training overview + Mermaid diagram linking to docs/system-architecture.md
  - docs/04-installation.md — setup/dependency commands and env/config
  - docs/05-user-guide.md — CLI/API usage, human gates, core workflows
  - docs/06-demo-scenarios.md — scenario table and expected highlights
  - docs/07-hands-on-labs.md — safe exercises using real commands
  - docs/08-verification.md — commands and links to observed evidence
  - docs/09-troubleshooting.md — observed error conditions and resolutions
  - docs/10-faq.md — scope/behavior questions
  - docs/11-quality-checklist.md — checked/unchecked quality items with evidence
- Existing docs/tests/scripts to inspect: <paths>
- Evidence files to read: docs/evidence.md, docs/gate-report.md, docs/verification.md, README.md, tests/evals/scripts.

REQUIREMENTS
1. Ground each claim in actual source, docs, tests, or observed command outputs; cite file:line or evidence doc where useful.
2. Do not invent commands, outputs, counts, timings, screenshots, or capabilities.
3. Mark unexecuted/unavailable/hosted/inferred items NOT VERIFIED.
4. Keep links relative to docs/; validate links, tables, fences, and placeholders.
5. Preserve existing user content; update only requested files or clearly stale facts.
6. Report files changed, validation performed, evidence limits, and NOT VERIFIED items.
```
