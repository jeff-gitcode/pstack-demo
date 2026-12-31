# UserJourneys

# UserJourneys Module Documentation

## Overview

The **UserJourneys** module is designed to facilitate the process of turning high-level goals into actionable playbooks and evidence contracts. It consists of two primary components: `UJ-001` for routing a goal and producing a verification contract, and `UJ-002` for verifying completion or blocking unverified work.

## UJ-001 — Route a Goal and Produce a Verification Contract

### Purpose
The **UJ-001** module is responsible for taking user goals, done criteria, and constraints, and routing them through the system to produce a playbook and an actionable evidence contract. This process ensures that the goal can be systematically broken down into steps that can be verified.

### Key Components

- **Goal**: The high-level objective or task.
- **Done Criteria**: Specific conditions that must be met for the goal to be considered complete.
- **Constraints**: Any limitations or requirements that affect how the goal is executed.
- **Playbook**: A structured set of steps and actions designed to achieve the goal.
- **Verification Contract**: A detailed plan outlining what evidence will be collected to verify each step.

### Workflow

1. **Initial Setup**:
   - Ensure the repository is synced with `uv sync --frozen`.
   - Validate the catalog using `uv run python -m pstack_poc catalog`.

2. **Goal Routing and Playbook Generation**:
   - Use `uv run python -m pstack_poc plan` to generate a playbook based on the provided goal, done criteria, and constraints.
   - The playbook will include matched triggers, ordered steps, and verification requirements.

3. **Verification Contract Inspection**:
   - Inspect the generated playbook for its matched triggers, steps, and verification contract details.
   - Ensure that each step has corresponding evidence requirements.

4. **Plan Submission**:
   - Submit a goal with specific done criteria to generate a detailed plan.
   - The plan will include any necessary approval steps if human gate conditions are met.

### Example Workflow

```bash
uv run python -m pstack_poc catalog  # Sync and validate the catalog
uv run python -m pstack_poc plan --request data/examples/feature_plan.json  # Generate a playbook
uv run python -m pstack_poc verify --request data/examples/verified_completion.json  # Verify completion
```

### Alternative and Failure Paths

- **Empty Done Criteria**: The system will prompt for clarification.
- **Unknown Playbook Override**: Lists unknown overrides and exits with an error code.
- **No Trigger Match**: Asks for a workflow or override.
- **Tied Trigger Score**: Names tied playbooks instead of guessing.

### Postconditions
- No external actions occur (`side_effects: []`).
- The returned plan can be submitted later with completion evidence.

## UJ-002 — Verify Completion or Block Unverified Work

### Purpose
The **UJ-002** module is responsible for verifying the completion of a goal based on the provided evidence and criteria. It ensures that all done criteria are met before marking the goal as complete, providing specific feedback if any criteria are not satisfied.

### Key Components

- **Completion Packet**: A structured object containing claimed state and evidence.
- **Verification Contract**: The detailed plan outlining what evidence is required for each step.
- **Evidence Requirements**: Specific conditions that must be met to verify completion.

### Workflow

1. **Initial Setup**:
   - Ensure the goal and done criteria are provided.
   - Submit a completion packet with claimed state and evidence.

2. **Verification Process**:
   - Use `uv run python -m pstack_poc verify` to check if all done criteria are met.
   - The system will provide `PASS` or specific `BLOCK` reasons based on the verification results.

3. **Handling Block Reasons**:
   - If any evidence is missing, incomplete, or fails validation, the system will block and provide detailed diagnostics.
   - Ensure that human approval steps are satisfied before marking the goal as complete.

### Example Workflow

```bash
uv run python -m pstack_poc verify --request data/examples/verified_completion.json  # Verify completion
```

### Blocking Paths

- **Missing Evidence**: Blocks with `missing_evidence` for criteria without evidence.
- **Failing Evidence**: Blocks if the evidence command fails or returns an incorrect exit code.
- **Malformed Evidence**: Blocks if the evidence field is not a list of objects.
- **Human Approval Missing**: Blocks if the human gate is required but not satisfied.
- **Claimed Done False**: Blocks if the claimed done criteria are false.

### Postconditions
- `PASS` requires zero gaps and respects the human gate.
- `BLOCK` preserves per-criterion diagnostics for corrective action.
- The verifier never re-runs commands or modifies workspace state.

## Integration with Other Modules

The **UserJourneys** module interacts closely with other modules such as:

- **PStack**: For generating playbooks and verifying completion.
- **Evidence Collection**: For gathering and validating evidence.
- **Verification Logic**: Ensuring that all criteria are met before marking a goal as complete.

## Mermaid Diagram (Optional)

```mermaid
graph TD;
    A[UserJourneys] --> B[UJ-001: Route Goal];
    B --> C[Generate Playbook and Verification Contract];
    C --> D[Verify Completion or Block Unverified Work];
    D --> E[Provide Feedback on Completion Status];
```

This diagram provides a high-level overview of the workflow within the **UserJourneys** module, highlighting its interaction with other components.