# 10 — FAQ

**Is this an LLM application?** No. It is a deterministic workflow router and verification gate. It implements the article's organizing contract, not model execution.

**Why are there 60 skills but only some appear in a plan?** The catalog validates the full 60-skill upstream set. Each playbook selects the small subset relevant to its checkpoints.

**Why do some plans require human approval?** The POC marks `shipping`, `autopilot-full`, `autopilot-stack`, and `worktree-cleanup` as gated because those upstream paths merge, hand off, or delete state. This is an `INFERRED` mapping documented in the requirements.

**Does `PASS` prove I ran the commands?** No. It proves every criterion has a structurally complete, zero-exit evidence attestation and any required approval is true. Re-execution and artifact authentication are out of scope.

**Why does `exit_code: false` block instead of passing?** JSON booleans are not integers for this gate; `false` is malformed, not `0`.

**Can I override routing?** Yes, set `"playbook": "<valid-id>"`. Unknown IDs return `CLARIFY`.

**Why did my valid-sounding goal route ambiguously?** Trigger routing is lexical. The response names tied candidates; add a specific trigger phrase or override.

**Can I add a UI or live model layer?** Only with an updated build contract and explicit approval. Level A stays model-free and green.

**Was hosted CI run?** No. The workflow skeleton exists; hosted execution is **NOT VERIFIED**.
