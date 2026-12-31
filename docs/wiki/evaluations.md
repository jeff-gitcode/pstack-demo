# Evaluations

### Documentation for `evals` Module

#### Overview

The `evals` module is a critical component in the evaluation framework of the pstack Proof-of-Concept (PoC). It provides a structured approach to testing and validating scenarios, ensuring that all functional requirements are met through comprehensive end-to-end tests. The module includes various sub-modules such as `adapter`, `checks`, `scenarios`, and `runner` which collectively form an integrated system for evaluating the PoC.

#### Purpose

The primary purpose of the `evals` module is to facilitate the creation, execution, and validation of scenarios that test the functionality of the pstack PoC. It ensures that each scenario is thoroughly evaluated against expected outcomes, providing a robust mechanism for quality assurance.

#### Key Components

1. **Adapter (`evals/adapter.py`)**:
   - **Purpose**: This component is responsible for creating cases from scenarios.
   - **Key Functions**:
     - `make_case_for(scenario)`: Generates a test case based on the provided scenario.
   
2. **Checks (`evals/checks.py`)**:
   - **Purpose**: Contains functions to evaluate and validate the outcomes of test cases.
   - **Key Functions**:
     - `evaluate_case(case)`: Evaluates whether a given test case passes or fails, returning detailed results.

3. **Scenarios (`evals/scenarios.py`)**:
   - **Purpose**: Defines all scenarios that need to be tested.
   - **Key Structures**:
     - `Scenario`: A class representing a specific testing scenario with predefined attributes and methods.
     - `all_scenarios()`: Returns a list of all defined scenarios.
     - `by_id(scenario_id)`: Retrieves a scenario by its unique ID.

4. **Runner (`evals/runner.py`)**:
   - **Purpose**: Orchestrates the execution of test cases and evaluates their outcomes.
   - **Key Functions**:
     - `run_suite()`: Executes all scenarios in the defined suite, evaluating each one for correctness.

#### How It Works

1. **Scenario Definition**:
   - Scenarios are defined in `evals/scenarios.py` using the `Scenario` class. Each scenario includes details such as expected outcomes and checks.
   
2. **Case Generation**:
   - The `make_case_for(scenario)` function from `adapter.py` generates a test case based on the provided scenario.

3. **Evaluation**:
   - The generated test case is passed to `evaluate_case(case)` in `checks.py`, which evaluates whether the outcome matches expectations.
   
4. **Execution and Validation**:
   - The `run_suite()` function from `runner.py` orchestrates the execution of all scenarios, ensuring that each one is evaluated for correctness.

#### Integration with Other Codebase Components

- **Scripts (`scripts/prepare_regression_demo.py`, `scripts/run_suite.py`)**: These scripts use the `evals` module to prepare and run test suites.
  
- **Tests (`tests/test_runner.py`, `tests/test_scenarios_contract.py`)**: Unit tests for the `evals` module ensure its functionality is correct.

#### Example Usage

```python
from evals.adapter import make_case_for
from evals.checks import evaluate_case
from evals.scenarios import by_id

# Create a test case from scenario S1
case, _ = make_case_for(by_id("S1"))

# Evaluate the test case
result = evaluate_case(case)

print(result)
```

#### Mermaid Diagram

```mermaid
graph TD;
    A[Main] --> B[run_suite]
    B --> C[evaluate_case]
    C --> D[get_path]
    
    A --> E[make_case_for]
    E --> F[evaluate_case]
    F --> G[get_path]
    
    A --> H[all_scenarios]
    I[Scenario] --> J[by_id]
    J --> K[make_case_for]
```

#### Conclusion

The `evals` module provides a comprehensive framework for testing and validating the pstack PoC. By defining scenarios, generating test cases, evaluating outcomes, and orchestrating execution, it ensures that all functional requirements are met through rigorous testing.

This documentation serves as a reference guide for understanding the structure, purpose, and usage of the `evals` module within the broader context of the project.