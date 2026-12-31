# AcceptanceCriteria

# Acceptance Criteria Module

## Overview

The **AcceptanceCriteria** module is responsible for ensuring that all criteria are met before proceeding with further actions in the system. It handles routing, verification, and blocking based on predefined acceptance rules.

### Purpose

- Ensure that catalog reports are valid.
- Route feature requests to appropriate components.
- Verify evidence provided by probes.
- Block execution if any criterion fails or is missing.

## Key Components

1. **Catalog Validation**
   - Validates the catalog for completeness and correctness.
   - Ensures no tampered counts, duplicate IDs, unknown references, missing files, or invalid JSON are present.

2. **Routing**
   - Routes feature requests to `feature` with specific criteria.
   - Routes playbooks based on unique probe goals and manual overrides.
   - Handles human-gated playbooks by requiring approval steps.

3. **Verification**
   - Verifies evidence provided for each criterion.
   - Checks for complete, failed, or malformed entries.
   - Ensures that required human gates are approved before proceeding.

4. **Blocking Mechanism**
   - Blocks execution if any criterion is not met.
   - Provides clear reasons for blocking and exit codes.

## How It Works

1. **Catalog Validation**
   - The module first validates the catalog to ensure it contains exactly 24 principles, 22 playbooks, 60 skills, and 2 subagents with `valid: true`.
   - Tests check for tampered counts, duplicate IDs, unknown references, missing files, and invalid JSON.

2. **Routing**
   - Routes feature requests by including 5 principles, 5 skills, `poteto-agent`, and one evidence requirement per criterion.
   - Routes playbooks based on unique probe goals; manual override works with specific outcomes for unknown overrides, no matches, and ties.
   - Human-gated playbooks (`shipping`, `autopilot-full`, `autopilot-stack`, `worktree-cleanup`) require approval steps.

3. **Verification**
   - Verifies evidence provided by probes to ensure it is complete, valid, and meets the required criteria.
   - Checks for zero exit codes, missing entries, non-integer/boolean exit codes, and human gate approvals.
   - Blocks execution if any criterion fails or is missing.

4. **Blocking Mechanism**
   - Blocks execution with specific reasons such as `PASS`, `BLOCK`, `CLARIFY`.
   - Provides clear exit codes for each outcome: `0` for `PASS`, `3` for `BLOCK`, and `2` for `CLARIFY`.

## Integration with the Codebase

- **Catalog Validation**: 
  - Tests are located in `tests/test_catalog.py`.
  - The probe script `scripts/probe_target.py` is used to generate catalog reports.

- **Routing**:
  - Feature requests routing logic is defined in `UJ-001-route-and-plan.md`.
  - Playbook routing and manual override handling are detailed in the same document.
  - Human-gated playbooks are handled by checking for `human_approved: true` in evidence.

- **Verification**:
  - Evidence verification rules are documented in `UJ-002-verify-and-block.md`.
  - Tests for evidence verification are located in `tests/test_verifier.py`.

- **Blocking Mechanism**:
  - Exit codes and blocking reasons are defined in both acceptance criteria documents.
  - The CLI handles these outcomes by providing appropriate feedback.

## Mermaid Diagram

```mermaid
graph TD;
    A[Catalog Validation] --> B_Routing["B(Routing)"];
    B --> C_Verification["C(Verification)"];
    C --> D[Blocking Mechanism];
```

This diagram provides a high-level overview of the flow from catalog validation to verification and blocking.