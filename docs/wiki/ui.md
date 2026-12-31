# UI

# Documentation for Dashboard Module

## Overview

The **Dashboard Module** is a web-based interface designed to provide users with real-time insights into the health of the system, as well as tools to run various commands and verify their outcomes. This module serves as a central point of interaction between the user and the underlying Python application.

### Purpose
- Provide an interactive dashboard for monitoring system health.
- Allow users to execute predefined and custom commands through a web interface.
- Display results and decisions from executed commands in a clear, structured manner.

## Key Components

1. **HTML/CSS/JavaScript**
   - **HTML**: Defines the structure of the web page, including buttons, text areas, and display elements.
   - **CSS**: Styles the HTML elements to ensure a clean and user-friendly interface.
   - **JavaScript**: Handles user interactions, such as button clicks, form submissions, and dynamic updates.

2. **Python Backend**
   - **Flask Application**: Serves as the web server and handles HTTP requests from the client-side JavaScript.
   - **API Endpoints**:
     - `/health`: Returns the current health status of the system.
     - `/api/catalog`: Runs a catalog command and returns its output.
     - `/api/probe`: Runs a probe command and returns its output.
     - `/api/plan`: Builds a plan based on user input and returns the result.
     - `/api/verify`: Verifies a completion request and returns the outcome.
     - `/api/regression`: Runs regression tests and compares results.

3. **Command Execution**
   - **run_python**: Executes Python commands passed through API endpoints.
   - **_display_command**: Formats and displays command output in the dashboard.
   - **_parse_json**: Parses JSON responses from executed commands to extract relevant information.

## How It Works

1. **User Interaction**:
   - Users interact with the web interface by clicking buttons, filling out forms, or submitting requests via API endpoints.
   
2. **Request Handling**:
   - The Flask application receives HTTP requests and routes them to appropriate handlers based on the URL path.
   - For example, a POST request to `/api/catalog` triggers the `run_catalog` function.

3. **Command Execution**:
   - Commands are executed using Python's subprocess module or similar mechanisms.
   - The output of these commands is captured and processed by the backend.

4. **Result Display**:
   - Results from command execution are displayed on the dashboard in a structured format, including metrics, decisions, and summaries.
   - Decisions are categorized as "UNKNOWN", "RUNNING", "EXIT [code]", or specific outcomes like "GOOD" or "BAD".

5. **Health Check**:
   - The `/health` endpoint provides real-time health status updates to the dashboard.

## Diagram

To illustrate the flow of data and commands, a Mermaid diagram is provided below:

```mermaid
graph TD;
    A[User Interaction] --> B[HTML/CSS/JavaScript]
    B --> C[Flask Application]
    C --> D[run_python]
    D --> E[_display_command]
    D --> F[_parse_json]
    C --> G[API Endpoints: /health, /api/catalog, etc.]
    G --> H[Command Execution (Python)]
    H --> I[Output Capture]
    I --> J[_display_command]
    J --> K[Dashboard Display]
```

## Integration with the Rest of the Codebase

- **Flask Application**: The Flask application serves as a bridge between the web interface and the backend logic. It handles all incoming HTTP requests and routes them to appropriate functions.
- **Python Backend**: Functions like `run_python`, `_display_command`, and `_parse_json` are part of the Python backend, which processes commands and returns structured data for display on the dashboard.
- **API Endpoints**: These endpoints provide a RESTful interface for executing various commands and retrieving results. They are defined in the Flask application and interact with the command execution logic.

## Conclusion

The Dashboard Module provides a comprehensive web-based interface for monitoring system health, running commands, and verifying outcomes. It integrates seamlessly with the Python backend to ensure efficient and accurate data processing and display. This module is crucial for maintaining transparency and providing actionable insights into the system's operations.

---

This documentation covers the purpose, key components, and workflow of the Dashboard Module, ensuring that users and developers understand its functionality and integration within the broader codebase.