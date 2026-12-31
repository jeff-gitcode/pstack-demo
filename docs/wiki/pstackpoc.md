# PStackPOC

### Documentation for `src/pstack_poc/verifier.py`

#### Purpose

The `verifier.py` module is responsible for verifying the completion of tasks based on predefined criteria. It ensures that all necessary steps and conditions are met before a task can be considered complete. This includes validating evidence provided by users, checking human approvals, and ensuring that all required criteria have been satisfied.

#### Key Components

1. **Verification Logic**: The core functionality of this module is encapsulated in the `verify_completion` function.
2. **Criteria Validation**: Functions to validate individual criteria entries.
3. **Human Gate Handling**: Logic for handling human approval gates.
4. **Decision Making**: Determining whether a task passes or fails based on the validation results.

#### How It Works

1. **Input Parsing**:
   - The `verify_completion` function receives structured input data, including evidence and human approvals.
   
2. **Criteria Validation**:
   - Each criterion is validated to ensure that all required fields are present and valid.
   - Specific checks include verifying the command executed, artifact provided, and exit code.

3. **Human Gate Handling**:
   - If a human gate is required, it checks whether the user has approved the task.
   
4. **Decision Making**:
   - Based on the validation results, a decision is made to either pass or block the task.
   - Detailed feedback is provided in the form of gaps and criteria status.

#### Key Functions

1. **`verify_completion(goal: str, done_criteria: List[str], constraints: List[str], playbook: Dict[str, Any], human_gate: Dict[str, bool], evidence: List[Dict[str, Any]], human_approved: Optional[bool]) -> Tuple[str, Dict[str, Any]]`**:
   - **Parameters**:
     - `goal`: The overall goal of the task.
     - `done_criteria`: A list of criteria that need to be verified.
     - `constraints`: Additional constraints for the task.
     - `playbook`: The playbook defining the task's structure and requirements.
     - `human_gate`: Information about any human approval gates.
     - `evidence`: Evidence provided by the user, including commands executed and artifacts generated.
     - `human_approved`: Whether the human gate has been approved.
   - **Returns**:
     - A tuple containing the decision (`PASS` or `BLOCK`) and detailed verification data.

2. **`_validate_evidence(criterion: str, evidence_entry: Dict[str, Any]) -> List[str]`**:
   - Validates a single evidence entry for a given criterion.
   - Returns a list of reasons why the evidence might be invalid.

3. **`_handle_human_gate(gate_required: bool, human_approved: Optional[bool]) -> Dict[str, Any]`**:
   - Handles the logic around human approval gates.
   - Returns details about whether the gate was satisfied or not.

4. **`generate_verification_data(criteria_status: List[Dict[str, Any]], gaps: List[Dict[str, Any]], ignored_extra_evidence: int) -> Dict[str, Any]`**:
   - Generates detailed verification data based on the validation results.
   - Includes information about criteria status and any gaps found.

#### Integration with Other Modules

1. **`src/pstack_poc/app.py`**: The `verify_completion` function is called from here to process incoming requests for task verification.
2. **`src/pstack_poc/domain.py`**: Provides definitions for playbooks, human gates, and other domain-specific objects used in the verification logic.
3. **`src/pstack_poc/routing.py`**: Contains functions that route tasks through different stages of processing, including calling `verify_completion`.
4. **`src/pstack_poc/planner.py`**: Provides context for playbooks and human gates, which are essential inputs to the verification process.

#### Example Usage

```python
from src.pstack_poc.verifier import verify_completion

# Sample input data
goal = "Deploy new server"
done_criteria = ["server_up", "database_running"]
constraints = []
playbook = {"human_gate": {"required": True, "approved": False}}
evidence = [
    {"criterion": "server_up", "command": "ping -c 4 localhost", "artifact": "/tmp/ping.txt", "exit_code": 0},
    {"criterion": "database_running", "command": "psql -l", "artifact": "/tmp/db_status.txt", "exit_code": 1}
]
human_approved = False

# Verify the completion
decision, data = verify_completion(goal, done_criteria, constraints, playbook, human_gate=playbook["human_gate"], evidence=evidence, human_approved=human_approved)
print(f"Decision: {decision}")
print(f"Data: {data}")
```

#### Mermaid Diagram (Optional)

```mermaid
graph TD;
    A[Verify Completion] --> B{Is Human Gate Required?}
    B -- Yes --> C[Check Human Approval]
    C --> D[Generate Verification Data]
    B -- No --> E[Validate Evidence]
    E --> F[Generate Verification Data]
    D|F --> G[Return Decision and Data]
```

This diagram illustrates the flow of the verification process, including handling human gates and validating evidence.

#### Conclusion

The `verifier.py` module plays a critical role in ensuring that tasks are completed correctly by validating all necessary criteria and handling human approvals. It integrates seamlessly with other modules to provide robust task verification capabilities.