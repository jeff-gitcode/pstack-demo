# pstack-demo — Wiki

## Project Overview

### Introduction

**pstack-demo** is a Proof-of-Concept (POC) module designed to implement a deterministic workflow router and verification gate based on the article's organizing contract. The goal is to validate structured attestations for each workflow step, ensuring completeness and correctness. This POC includes features such as Playwright E2E + Allure evidence, narrated walkthrough video/GIF, local Ollama live review, Promptfoo eval, local MCP server, and CodeGraph/GitNexus code intelligence.

### Architecture

The architecture of `pstack-demo` is designed to ensure a clear separation of concerns while maintaining seamless integration between different components. The key modules include:

- **UserJourneys**: Facilitates the process of turning high-level goals into actionable playbooks and evidence contracts.
- **AcceptanceCriteria**: Ensures that all criteria are met before proceeding with further actions in the system.
- **Evals**: A comprehensive evaluation framework for testing and validating scenarios.
- **Scripts**: Various scripts used for different tasks such as E2E, video processing, and verification.
- **UI**: Provides a web-based dashboard for monitoring system health and executing commands.

### Key End-to-End Flows

1. **UserJourneys → AcceptanceCriteria**
   - The `UserJourneys` module routes user goals through the system to produce a verification contract.
   - The `AcceptanceCriteria` module validates this contract against predefined rules, ensuring that all necessary criteria are met.

2. **Evals → UserJourneys**
   - The `evals` module runs comprehensive end-to-end tests and scenarios.
   - Test results are used by the `UserJourneys` module to ensure that playbooks and evidence contracts are valid.

3. **Scripts → Evals**
   - Various scripts, such as those for video processing and E2E testing, interact with the `evals` module to generate and validate test data.
   - These scripts also provide evidence and artifacts used by other modules.

4. **UI → Scripts**
   - The web-based dashboard allows users to execute predefined and custom commands through a web interface.
   - Results from these commands are displayed on the dashboard, providing real-time insights into system health and performance.

### Mermaid Architecture Diagram

```mermaid
graph TD;
    A[Main] --> B[UserJourneys];
    B --> C[Evals];
    C --> D[Scripts];
    D --> E[UI];
    F[AcceptanceCriteria] --> B;
    B --> G[Verify_completion];
    G --> H[Playbook];
```

### Getting Started

To set up and run the project, follow these steps:

1. Clone the repository:
   ```sh
   git clone https://github.com/jeff-gitcode/pstack-demo.git
   ```

2. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```

3. Run the main script to start the POC:
   ```sh
   python scripts/main.py
   ```

### Documentation

For detailed information on each module, refer to the following documentation pages:

- **UserJourneys**: [UserJourneys](userjourneys.md)
- **AcceptanceCriteria**: [AcceptanceCriteria](acceptancecriteria.md)
- **Evals**: [Evals](evaluations.md)
- **Scripts**: [Scripts](scripts.md)
- **UI**: [UI](ui.md)

### Contributing

Contributions are welcome! If you have any questions or need further clarification, feel free to reach out.

---

This overview should give new developers a clear understanding of the project's purpose and architecture. For more detailed information on specific modules, please refer to their respective documentation pages.