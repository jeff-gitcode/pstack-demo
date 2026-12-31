# Reusable Prompt — Generate System Architecture Markdown from a URL

Use this prompt with `jeff-explore-code-skill` to generate or update `docs/system-architecture.md` from a URL supplied by the user.

- **Skill:** `jeff-explore-code-skill` — explore the repository as a senior engineer; use available code intelligence before broad searches; combine static structure with Git history, blame, commits, and pull requests; distinguish direct evidence from inference.
- **Input:** one or more URLs to a repository, specification/documentation page, folder, pull request, or source file, plus optional local checkout, scope, and output path.
- **Output:** `docs/system-architecture.md` (or the requested path), grounded in the supplied URL and observed repository/specification evidence.
- **Companion documents:** [`build-contract.md`](../docs/build-contract.md) for scope, command manifest, and evidence rules; [`system-architecture.md`](../docs/system-architecture.md) for the current architecture document; [`verification.md`](../docs/verification.md) for layer verification and gaps.
- **Evidence labels:** observed results are **VERIFIED**; unexecuted, unavailable, hosted-only, or inferred claims are **NOT VERIFIED** or labelled as inference.

## Required inputs

| Input | Required | Meaning |
|---|---|---|
| Source URL | yes | URL to the repository, specification, documentation page, folder, PR, or file to analyze |
| Output path | optional | Target Markdown file; default `docs/system-architecture.md` |
| Local checkout | optional | Existing local clone/path to inspect; if absent, fetch/clone into a temporary or user-level location without modifying source |
| Branch/tag/commit | optional | Ref to analyze; record the resolved commit and retrieval date |
| Scope | optional | `full Parts I-IV`, `Part I only`, or specific sections to create/update |
| Target focus | optional | Component, service, feature, or question to emphasize within the source |

## Copy-paste prompt

```text
Use jeff-explore-code-skill to generate or update the system architecture Markdown
document from the URL input below.

INPUTS
- Source URL: <URL_OR_PATH>
- Local checkout (optional): <PATH>
- Output path: <docs/system-architecture.md>
- Branch/tag/commit (optional): <REF_OR_DEFAULT_BRANCH>
- Scope: <full Parts I-IV | Part I only | update specific section>
- Target focus (optional): <COMPONENT_OR_QUESTION>

PHASE 1 — RESOLVE SOURCE AND EVIDENCE
1. Read the source URL directly and record:
   - exact URL/path, retrieval date, access result;
   - resolved repository, branch, commit/HEAD, clean/dirty state, remotes/tags if available;
   - whether the source is a repository, specification/documentation page, PR, or mixed set.
2. If the URL points to a specification/documentation page, read the full page and only
   the linked pages needed to establish scope, interfaces, data, verification, and
   acceptance criteria. Cite section headings/anchors for claims from documents.
3. If the URL points to a repository and no local checkout exists, clone or fetch it
   into a temporary/user-level path; do not modify the source repository. If access is
   blocked or incomplete, record the blocker and stop the affected sections; do not invent.
4. Check availability of CodeGraph/GitNexus, PR metadata, blame, and Git history, including whether the `codegraph_explore` MCP tool is exposed and whether a local index exists (`codegraph status`). If the MCP tool is absent but the `codegraph` CLI is installed, initialize a local-only index (`codegraph init --local-only -y <repo>`) and run `codegraph explore "<query>" -p <repo>` to ground call paths and dependencies, recording the observed output. If GitNexus MCP is absent but the `gitnexus` CLI is installed, run `npx gitnexus analyze` and cite `npx gitnexus impact "<symbol>" --direction upstream` / `detect-changes --scope all` results; `npx gitnexus wiki` is optional and needs an approved LLM provider. If neither is available, use targeted searches and direct reads; report the exact tool/index limitation and mark CodeGraph/GitNexus MCP-dependent claims **NOT VERIFIED**. Distinguish an unavailable tool from an empty result (e.g. `gh pr list` → `[]` because no PRs exist) and from a native alternative that was verified (e.g. `git log`/`git blame`); never lump verified or empty-result items under "tool not exposed". If generated wiki pages are copied into `docs/wiki/` for publication, fix flat generated cross-links to real filenames and remove literal placeholder tokens so authored-Markdown validation passes without a broad exclusion.

PHASE 2 — INVESTIGATE WITH jeff-explore-code-skill
1. Identify entry points, runtime surfaces, major functions/classes, dependencies,
   data flow, configuration, fixtures, tests/evaluation suites, scripts, UI, and CI.
2. Trace each major call path from entry point to downstream calls, side effects,
   outputs, error branches, and exit codes.
3. Inspect Git history, blame, related commits/PRs, and ownership where available.
   Do not infer causation from recency alone; cite source diffs when discussing changes.
4. Separate direct evidence from inferred relationships. Cite file:line for source
   claims and document section/line references for specification claims. Never invent
   components, commands, outputs, test counts, metrics, screenshots, URLs, or capabilities.

PHASE 3 — WRITE OR UPDATE THE DOCUMENT
Write the output file with the requested scope. Use Parts I-IV when full scope is
requested; otherwise write the selected parts and state which parts are omitted.

Part I — System Architecture
- Header metadata: date, source URL, repository/commit, scope, method, evidence availability.
- Evidence availability: source, Git history, PR/blame, CodeGraph/GitNexus, runtime evidence, limits.
- Architecture summary: layers, runtime topology, one-paragraph mental model.
- Component diagram using Mermaid; use actual component names only.
- Module inventory table: path/module, responsibility, key symbols with file:line.
- Entry points and call flow: table plus numbered call chains and a Mermaid sequence/flow diagram.
- Run lifecycle, state, and failure handling: step sequence and failure taxonomy.
- Data, configuration, interface, and observability contracts.
- Dependencies and runtime topology: manifest dependencies, import graph, services/ports/resources.
- Tests, probes, and verification evidence: counts and observed results only; map tests to components.
- Git history context where available: commits, branches/tags, PR/blame availability.
- Technical debt, risks, unknowns, and NOT VERIFIED items with evidence and mitigation/status.
- Required-evidence checklist and limits of the architecture review.

Part II — System Detailed Design (when in scope)
- Detailed class/data model with a Mermaid class/flow diagram and field invariants.
- Configuration, validation, CLI, and algorithm descriptions with file:line steps.
- Deterministic and runtime loop flows with decision tables and sequence diagrams.
- Error/return/exit-code catalog and edge cases.
- State, concurrency, performance, resource, and determinism analysis.
- Design rationale traceability, change recipes, and detailed verification coverage matrix.

Part III — User Journeys (when in scope)
- Actors, surfaces, journey inventory, and journey map using Mermaid.
- Step tables with actor, goal, preconditions, exact command/action, expected result,
  observed evidence path, failure/recovery branch, and verified vs NOT VERIFIED status.
- Journey coverage matrix across docs, tests/probes, scripts/entry points, and evidence.
- Evidence-based pain points/opportunities; do not fabricate user research.

Part IV — Verification Tooling Inventory (when in scope)
- Verification stack by layer with exists/verified status and journey coverage.
- Repo-native verification components: component, type, exact entry command, what it verifies.
- Installed tools/package/CLI availability checked from the actual environment; label
  missing optional tools, external accounts, and NOT VERIFIED items clearly.
- Optional UI/dashboard/reporting/observability options only with observed availability.
- Journey-to-tooling matrix, prioritized recommendation, verification gaps, observed checks.

RULES
- Read-only investigation unless explicitly asked to implement; do not commit unless requested.
- Preserve existing document sections, numbering, and links when updating; refresh the contents
  header if the document has one.
- Use Mermaid for diagrams; do not use ASCII/box-drawing diagrams. Keep node and participant
  names identical to actual source paths/symbols and evidence-backed names.
- No secrets, tokens, credentials, private URLs, or real PII in the document.
- Mark unexecuted or unverifiable statements **NOT VERIFIED**; label inferences.
- Validate the final Markdown: no unresolved placeholders, consistent table column counts,
  resolving relative links, balanced code fences, and plausible Mermaid blocks.
- Report: source URL and resolved commit, output path, parts/sections written, validation
  performed, evidence limitations, NOT VERIFIED items, and whether any source code was changed.
```

## Output validation checklist

- [ ] Source URL, resolved branch/commit, retrieval date, and access result are recorded.
- [ ] Every architectural claim cites source `file:line` or document section evidence.
- [ ] Entry points and call chains are traced from actual source, not inferred from names.
- [ ] Mermaid diagrams use actual component/symbol names and cover the main flow(s).
- [ ] Part I–IV scope is complete or omitted parts are explicitly stated.
- [ ] Verified results are separated from inference and **NOT VERIFIED** items.
- [ ] Markdown tables, links, fences, and placeholders validate.
- [ ] No secrets, credentials, private URLs, or real PII appear.
- [ ] Existing sections/links were preserved when updating the document.
