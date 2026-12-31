# Tests

### Documentation for `evals` Module

#### Purpose
The `evals` module is a critical component in our software development process, responsible for evaluating various aspects of the codebase, including scenarios, tests, and fault handling mechanisms. It ensures that all functional requirements are met by running predefined test cases and validating their outcomes.

#### Key Components

1. **Scenarios**
   - **Purpose**: Scenarios represent individual test cases or functional units to be evaluated.
   - **Components**:
     - `by_id`: A function that retrieves a scenario by its unique ID.
     - `all_scenarios`: A collection of all predefined scenarios.

2. **Runner**
   - **Purpose**: The runner is responsible for executing the scenarios and handling their outcomes.
   - **Components**:
     - `run_suite`: Executes a suite of scenarios, returning results based on the defined faults and outcomes.

3. **Fault Handling Mechanisms**
   - **Purpose**: These mechanisms allow for controlled failures in testing to ensure robustness and flexibility.
   - **Components**:
     - `accept_unverified`: Allows unverified evidence to pass through.
     - `drop_human_gate`: Bypasses the human approval gate during testing.

4. **Scenario Results**
   - **Purpose**: Stores and manages the results of executed scenarios, including passed, failed, or skipped states.
   - **Components**:
     - `ScenarioResult`: A class that encapsulates the result of a scenario execution.

#### How It Works

1. **Scenarios Initialization**
   - Scenarios are defined in the `evals/scenarios.py` module and stored in the `all_scenarios` collection. Each scenario is uniquely identified by an ID.
   
2. **Scenario Execution**
   - The runner (`run_suite`) takes a suite of scenarios as input and executes them one by one.
   - For each scenario, it checks for any defined faults (e.g., `accept_unverified`, `drop_human_gate`).
   - Based on the outcome, it updates the scenario result.

3. **Fault Handling**
   - Faults are predefined conditions that can alter the behavior of the runner during execution.
   - For example, `accept_unverified` allows scenarios with unverified evidence to pass, while `drop_human_gate` bypasses human approval requirements.

4. **Result Aggregation**
   - After all scenarios have been executed, the results are aggregated and returned as a summary.
   - The summary includes details such as passed, failed, or skipped scenarios, along with any fault overrides applied during execution.

#### Integration with Other Modules

1. **UI Module (`tests/test_ui.py`)**:
   - The UI module interacts with the `evals` module to display test results and manage user interactions.
   - It uses functions like `_post` and `_get` from the `ui/app.py` module to communicate with the runner.

2. **CLI Module (`tests/test_cli.py`)**:
   - The CLI module provides command-line interfaces for running tests and managing scenarios.
   - It interacts with the `evals` module through functions like `_json_output` and `_write`.

3. **Planner Module (`tests/test_planner.py`)**:
   - The planner module is responsible for creating and normalizing plans based on user inputs.
   - It uses the `ScenarioResult` class from the `evals` module to store and manage plan outcomes.

#### Mermaid Diagram

```mermaid
graph TD
    A[UI Module] --> B[run_suite]
    B --> C[Scenarios Collection]
    C --> D[Scenario Execution]
    D --> E[Fault Handling Mechanisms]
    E --> F[Result Aggregation]
    F --> G[Planner Module]
    G --> H[Scenario Normalization]
    A --> I[CLI Module]
    I --> J[Scenario Definition]
    J --> K[Scenarios Collection]

    subgraph "Runner"
        B
        C
        D
        E
        F
    end

    subgraph "UI & CLI Interaction"
        A
        I
    end

    subgraph "Planner"
        G
        H
    end
```

#### Conclusion

The `evals` module plays a crucial role in ensuring the quality and robustness of our software by providing a structured framework for testing and scenario management. It integrates seamlessly with other modules, such as the UI and CLI, to provide comprehensive test coverage and flexible fault handling mechanisms.

This documentation aims to provide a clear understanding of the `evals` module's purpose, components, and interactions within the broader codebase.