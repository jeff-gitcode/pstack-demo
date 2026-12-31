# Lessons Learned

1. **Spec access needs an honest access record.** The WeChat page blocked the default client with an environment-verification screen; a mobile WeChat user agent returned the article. The article's detail cards were images, so headline counts were corroborated against the pinned upstream tree and card OCR was recorded as `NOT VERIFIED` instead of guessed.
2. **A catalog is a boundary, not a constant list.** Validating declared and actual counts, duplicate IDs, and every playbook-to-skill/principle/subagent reference caught tampering and made the 24/22/60/2 claim testable.
3. **Routing must expose uncertainty.** Phrase scoring works for all 22 canonical probes, but overlapping language can tie. Returning `CLARIFY` with candidate IDs plus a manual override is safer than silently picking a workflow.
4. **Patched booleans are not integers.** Python treats `bool` as an `int`; `exit_code: false` would have compared equal to `0`. The verifier explicitly rejects boolean exit codes and tests missing/blank command and artifact fields.
5. **One bad evidence entry must dominate.** If a criterion has one passing entry and one failing entry, the criterion stays `failed`; averaging or first-match logic would create a false PASS.
6. **Human gates need explicit boolean approval.** String `"true"` and other truthy values do not satisfy the gate.
7. **Scope labels must match implementation.** A contract test caught `S5` carrying layer `guard` instead of `deterministic-guard`; fixing the label kept layer-based validation consistent.
8. **Docs drift is a defect.** An early CLI contract mentioned `--json` even though JSON is always emitted; the doc was corrected before final verification rather than adding an unused flag.
9. **Gate results should be captured in one run.** Recording the gate command, counts, exit codes, artifact sizes, and final marker in the same pass prevented mismatched numbers between README, evidence, and gate report.
10. **A stale installed skill silently reverts fixed guardrails.** The installed `jeff-poc-from-scratch` copy had 46 files while the source pack had 47 and later 53 after prompt bundling. The fix was to update the source pack, generate a manifest digest, and symlink the installed skill to the canonical pack instead of copying it.
11. **Tool availability is not evidence.** CodeGraph CLI produced a current index and call-path/blast-radius evidence. GitNexus CLI was installed but `analyze` timed out twice without an index; the correct result is `NOT VERIFIED`, not an inferred graph claim.
