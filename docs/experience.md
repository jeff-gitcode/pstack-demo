# Experience Notes

## What was built

A compact pstack-inspired workflow gate: validate the catalog, route a goal to one of 22 playbooks, compose the plan and evidence contract, then pass or block completion based on per-criterion evidence and human approval. The deterministic Layer A harness includes 152 tests, a 32-check probe, an 11-scenario suite, gate, regression exports, compare, and an architecture/evidence/training documentation set.

## What worked well

- Keeping routing metadata in JSON made all 22 workflows visible and testable with one probe table.
- Separating domain parsing, routing, planning, and verification kept each module small and made failure cases easy to test.
- Defining scenarios by exact data paths produced precise failure reasons in regression exports.
- Treating evidence checks fail-closed (any failing entry blocks) avoided ambiguity.

## What was difficult

- Getting the linked article past WeChat's environment-verification page; the mobile WeChat UA solved it.
- Avoiding trigger collisions among 22 playbooks without hardcoding a monolithic if/else chain.
- Keeping docs and implementation in lockstep (CLI flags, module mapping, human-gate list).

## Advice for reuse

1. Start by pinning the source and counting its catalog entities; never trust a headline count without checking.
2. Make clarification a first-class decision with reasons, not an exception page.
3. Put evidence rules in tests before adding scenarios, especially malformed input and mixed pass/fail entries.
4. Keep Level A model-free. Add live/UI layers only under a separately approved scope.
5. Re-run the final gate from the final tree and record only those results.

## Backfill pass

After comparing with `ai-playwright-demo`, the source pack was updated to bundle all six reusable prompts with link rewriting, a manifest digest, freshness checks, starter CI gate/regression steps, and explicit evidence-retention wording. `pstack-demo` then adopted the three Level A-relevant prompts, committed 54,665 bytes of sample evidence, expanded CI, and recorded CodeGraph CLI evidence plus a GitNexus timeout. This closed the skill-contract gaps without pulling Level B layers into scope.

## Level B and optional layers

Added a stdlib dashboard with subprocess-backed APIs, four real Playwright journeys, Allure directory/single-file reports with actual Trace Viewer verification, a narrated/subtitled video with GIF and post-only rebuild, advisory local Ollama review, five Promptfoo local-provider cases, a stdio MCP server, and CodeGraph/GitNexus indexes plus wiki. The default deterministic gate remained model-free and unchanged in intent; optional layers are separate commands. The biggest environment lesson was to run Linux-native GitNexus/Promptfoo binaries in WSL rather than Windows shims.
