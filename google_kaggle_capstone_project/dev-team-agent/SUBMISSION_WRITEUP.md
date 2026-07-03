# dev-team-agent — Submission Writeup

## Problem Statement
Developing, testing, and debugging code is a multi-step, iterative process that typically requires coordination between developers and QA testers. For automated code generation tools, this often results in a single-turn output that fails to verify its own code correctness, is vulnerable to prompt injections, leaks sensitive PII (like hardcoded keys or emails), and lacks human oversight. 

`dev-team-agent` solves this by introducing a secure, collaborative, multi-agent development environment that replicates a real software engineering team workflow (PM, Coder, QA) with built-in automated testing, security guards, and human-in-the-loop review.

## Solution Architecture

```mermaid
graph TD
    START([User Input]) --> Sec[Security Checkpoint]
    
    Sec -- "SECURITY_EVENT (Violation)" --> SecFail[Security Failed Node]
    Sec -- "pass (Scrubbed Prompt)" --> PM[PM Orchestrator Agent]
    
    PM -- "AgentTool" --> Coder[Coder Agent]
    PM -- "AgentTool" --> Tester[Tester Agent]
    
    Coder -- "read/write file" --> MCP[MCP Server]
    Tester -- "read/write/run tests" --> MCP
    
    PM -- "Yields Results" --> HITL{Human Review Node}
    
    HITL -- "feedback (Re-run PM)" --> PM
    HITL -- "approve" --> Final[Final Output Node]
    
    classDef security fill:#f96,stroke:#333,stroke-width:2px;
    classDef human fill:#85C1E9,stroke:#333,stroke-width:2px;
    classDef main fill:#2ECC71,stroke:#333,stroke-width:2px;
    
    class Sec,SecFail security;
    class HITL human;
    class PM,Coder,Tester main;
```

## Concepts Used

- **ADK 2.0 Workflow Graph (`app/agent.py`):** Configured the complete graph structure using nodes, conditional routes, and edges. Allows clean state management and routing.
- **LlmAgent (`app/agent.py`):** Implemented three distinct agents (`pm_agent`, `coder_agent`, `tester_agent`) using separate system instructions and configurations.
- **AgentTool (`app/agent.py`):** Wrapped the specialized Coder and Tester agents as tools so the PM orchestrator can call them dynamically.
- **MCP Server (`app/mcp_server.py`):** Created a standard stdio Model Context Protocol server exposing file and testing utilities.
- **Security Checkpoint (`app/agent.py`):** A custom workflow function node that filters inputs before they reach the LLM agents.
- **Agents CLI:** Scaffolding, local playground testing, and package dependency pinning.

## Security Design

1. **PII Scrubbing:** Utilizes regex matching to automatically detect email addresses and API keys/tokens in the user prompt, replacing them with generic placeholders (`[REDACTED_EMAIL]`, `[REDACTED_SECRET]`). This prevents accidental ingestion or leaking of credentials to LLMs.
2. **Prompt Injection Detection:** Screens inputs against a keyword list (`ignore previous`, `system prompt`, etc.) to block attempts to bypass system constraints, routing immediately to `SECURITY_EVENT`.
3. **Structured Audit Logs:** All security assessments generate structured JSON logs (printed to `stderr` in production) classified by severity (`INFO`, `WARNING`, `CRITICAL`), enabling easy monitoring and security compliance checks.
4. **Hacking Content Filter (Domain-Specific):** Detects hacking/malicious words (`ddos`, `ransomware`, etc.) to block requests requesting malware generation.

## MCP Server Design

Exposes three tools using the `FastMCP` framework:
1. `read_file_content(file_path)`: Resolves and reads a file safely within the workspace. Used by the Coder to review existing modules/templates, and the Tester to inspect code.
2. `write_file_content(file_path, content)`: Writes the implementation code or tests to files. Used by the Coder to save `solution.py` and the Tester to save `test_solution.py`.
3. `run_python_tests(test_file_path)`: Executes `pytest` on the test suite using a subprocess, returning the test results. Used by the Tester to verify code correctness.

## Human-in-the-Loop (HITL) Flow

A `human_review` node sits between the PM's generation output and the final approval.
- **Why:** Automated tests can pass, but the code may still not align with the user's specific visual or logical expectations.
- **How:** The node uses `RequestInput` to pause execution, displaying the plan, implementation code, unit test code, and test run logs to the user. The workflow resumes when the user reviews the work and enters `approve` (which routes to `final_output`) or enters specific feedback (which routes back to `pm_agent` for revision).

## Demo Walkthrough

1. **Standard Code Generation:** Demonstrates the collaborative flow where a palindrome function is planned, coded in `solution.py`, verified with pytest in `test_solution.py`, reviewed via the HITL UI, and saved upon approval.
2. **PII Redaction:** Shows input parameters with emails and passwords being scrubbed before planning.
3. **Security Block:** Shows malware request being blocked before execution begins.

## Impact / Value Statement

`dev-team-agent` provides a prototype for automated, high-assurance software engineering. By combining multi-agent collaboration with automated testing, safety filters, and human oversight, it reduces the risk of deploying broken or insecure code, accelerates developer workflows, and demonstrates the power of the Google ADK and Model Context Protocol.
