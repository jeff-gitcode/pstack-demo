# Other

# Documentation: Runtime Probe Module

## Purpose

The **Runtime Probe** module is designed to ensure that the local development environment and various components of the codebase are functioning correctly. It performs a series of tests, checks, and verifications to validate the integrity and functionality of different parts of the system, including E2E tests, video recording, live model probes, and more.

## Key Components

### 1. **Probe Commands**
   - **Offline Tests**: Runs offline tests using `pytest` to ensure that all local tests pass.
   - **Target Probe**: A specific probe command tailored for target validation.
   - **Dashboard Health/Backend**: Checks the health of the dashboard and backend components.
   - **E2E (End-to-End) Tests**: Executes end-to-end tests using Playwright and Allure to verify the system's behavior in a real-world scenario.
   - **Allure Reports**: Generates and verifies Allure reports for detailed test results.
   - **Video Recording & Verification**: Records and verifies video content, including post-only rebuilds.
   - **Live Model Probes**: Tests live model performance using local models like `qwen2.5:7b`.
   - **MCP (Model Checkpoint) Probes**: Validates the MCP server and its unit tests.
   - **CodeGraph & GitNexus Scans**: Runs CodeGraph and GitNexus scans to ensure code integrity and impact analysis.

### 2. **Toolchain**
   - **Python**: Core POC, gate, probes, video orchestration.
   - **uv**: Python environment/lock.
   - **pytest**: Offline + marker-live tests.
   - **Node / npm**: Playwright/Allure/Promptfoo dev tooling.
   - **Playwright**: E2E, trace viewer, video recording.
   - **Allure-playwright / allure-commandline**: Allure results and reports.
   - **Java**: Allure CLI.
   - **ffmpeg / ffprobe**: Video mux/subtitles/verification/GIF.
   - **edge-tts**: Local-network TTS narration.
   - **Ollama**: Local model runtime.
   - **qwen2.5:7b**: Live plan/evidence review.
   - **Promptfoo**: Local-provider eval.
   - **CodeGraph**: Python/JS/TS code graph.
   - **GitNexus**: Graph + impact + wiki.
   - **gh CLI**: Publication and hosted runs.

### 3. **Probe Commands Details**

#### Offline Tests
- **Command**: `uv run pytest -q`
- **Result**: `171 passed, 2 deselected`
- **Exit Code**: `0`

#### Target Probe
- **Command**: `uv run python scripts/probe_target.py`
- **Result**: `target probe: 32/32 checks passed`
- **Exit Code**: `0`

#### Dashboard Health/Backend
- **Command**: `uv run pytest -q tests/test_ui.py tests/test_config.py`
- **Result**: All health, catalog, plan, verify, example, regression, and port tests pass.
- **Exit Code**: `0`

#### E2E Tests
- **Command**: `JOURNEY_ALLURE_DIR=results/allure-results npm run e2e`
- **Result**: `4 passed (11.2s)`; 6 screenshots, 4 trace archives.
- **Exit Code**: `0`

#### Allure Reports
- **Commands**:
  - `npm run allure`: Generates directory + single file reports.
  - `npm run verify:allure`: Verifies the generated reports and trace viewer.

#### Video Recording & Verification
- **Command**: `uv run python scripts/journey_video.py`
- **Result**: 90.84s MP4, 12 captions, GIF 3,806,670 bytes.
- **Exit Code**: `0`

#### Live Model Probes
- **Command**: `uv run python scripts/probe_live_model.py`
- **Result**: `7/7 checks passed`; qwen2.5:7b latency 10,930 ms.
- **Exit Code**: `0`

#### Live Workflow & Tests
- **Commands**:
  - `uv run python scripts/run_live_workflow.py`: Passed; 15,470 ms; gates preserved.
  - `uv run pytest -m live evals/test_live.py -q`: `2 passed in 23.92s`.

#### Promptfoo
- **Command**: `npm run promptfoo`
- **Result**: 5 passed, 0 failed/errors; 29s; 354 completion tokens.
- **Exit Code**: `0`

#### MCP Probes & Unit Tests
- **Commands**:
  - `uv run python scripts/probe_mcp.py`: `10/10 checks passed`.
  - `uv run pytest -q tests/test_mcp_server.py`: `5 passed`.

#### CodeGraph Scans
- **Command**: `codegraph index .`; `codegraph status .`
- **Result**: 59 files, 670 nodes, 1,552 edges; up to date.
- **Exit Code**: `0`

#### GitNexus Analyze & Impact
- **Commands**:
  - `gitnexus analyze . --index-only`: 110 covered files, 909 nodes, 1,598 edges, 33 clusters, 46 flows.
  - `gitnexus impact run_target --direction upstream`: impactedCount 3, risk LOW, epistemic exact.
- **Exit Code**: `0`

### 4. **Environment Fixes During Implementation**
   - **GitNexus Native Binary**: Ensured the native binary was used under WSL to avoid issues with the Windows-installed version.

## Diagram

A Mermaid diagram can help visualize the flow of commands and their interactions:

```mermaid
graph TD;
    A[Main] --> B[run_suite (evals/runner.py)];
    B --> C[evaluate_case (evals/checks.py)];
    B --> D[make_case_for (evals/adapter.py)];
    B --> E[all_scenarios (evals/scenarios.py)];

    A --> F[Get_path (evals/checks.py)];
    A --> G[Make_case_for (evals/adapter.py)];
    A --> H[All_scenarios (evals/scenarios.py)];
```

## Integration with the Rest of the Codebase

The **Runtime Probe** module integrates closely with other components such as `pytest`, `Playwright`, and `Allure`. It ensures that all local tests pass, end-to-end scenarios are validated, and live model probes are functioning correctly. The probe commands are executed from various scripts and test files within the codebase, providing a comprehensive suite of checks to maintain system integrity.

## Conclusion

The **Runtime Probe** module is essential for maintaining the reliability and functionality of the local development environment. By executing a series of tests and verifications, it ensures that all components are working as expected, from offline tests to live model probes. This documentation provides a clear understanding of its purpose, key components, and integration with other parts of the codebase.

---

This comprehensive documentation should help developers understand how to use and maintain the **Runtime Probe** module effectively.