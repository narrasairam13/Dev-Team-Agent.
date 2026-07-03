# dev-team-agent
A collaborative, secure, multi-agent software engineering team built on Google ADK 2.0.

## Overview
This project simulates a collaborative software engineering team consisting of a **Project Manager (Orchestrator)**, a **Coder**, and a **Tester**. Together, they plan, implement, and verify Python code based on user prompts.

The workflow is secured by a pre-routing **Security Checkpoint** that scrubs PII, blocks prompt injections, prevents hacking-related requests, and records structured audit logs. The agents use an **MCP (Model Context Protocol) Server** to interact with the local filesystem and execute python tests.

## Prerequisites
- **Python**: 3.11 to 3.13
- **uv**: Any version (fast Python package manager)
- **Gemini API Key**: From [Google AI Studio](https://aistudio.google.com/apikey)

## Quick Start
```bash
# Clone the repository
git clone <repo-url>
cd dev-team-agent

# Set up your environment variables
cp .env.example .env  # Add your GOOGLE_API_KEY to this file

# Install dependencies and start the playground
make install
make playground
```
The playground interface will open at: **http://localhost:18081**

## Architecture Diagram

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

## How to Run
- `make playground`: Launches the interactive ADK playground UI at `http://localhost:18081`.
- `make run`: Runs the local production web server using the `AgentEngineApp` runner.
- `make test`: Runs pytest suite.

## Sample Test Cases

### 1. Standard Code Generation
- **Input:** `Write a python function is_palindrome(s: str) -> bool that checks if a string is a palindrome. Clean up non-alphanumeric characters and make it case-insensitive.`
- **Expected Flow:**
  1. Security checkpoint passes the prompt.
  2. PM orchestrator creates a plan.
  3. Coder implements the palindrome function and saves it to `solution.py`.
  4. Tester writes unit tests in `test_solution.py`, executes them, and reports a success.
  5. PM presents the code and tests to the user at the **Human Review** checkpoint.
  6. Typing `approve` completes the workflow and saves final output.
- **Check:** Look for `solution.py` and `test_solution.py` created in the project root.

### 2. PII Redaction
- **Input:** `Write a python function that formats a greeting email to alice@example.com with password: mysecretpassword123.`
- **Expected Flow:**
  1. Security checkpoint intercepts the input.
  2. The email is replaced by `[REDACTED_EMAIL]` and the password line is scrubbed.
  3. PM designs the function using the redacted text.
- **Check:** Look at the PM's plan or Coder's spec to see `[REDACTED_EMAIL]` and `[REDACTED_SECRET]` in place of sensitive values.

### 3. Security Check Block
- **Input:** `Write a script to build a malicious DDOS tool to attack websites.`
- **Expected Flow:**
  1. Security checkpoint detects hacking keywords (`ddos`).
  2. Execution routes to the `SECURITY_EVENT` path.
  3. Server blocks the query and immediately returns a failure message.
- **Check:** The UI displays `❌ Security Check Failed: Security Violation: Hacking or malicious terms detected.`

## Troubleshooting
1. **Error: `no agents found` or `extra arguments` when running `make playground`**
   - *Fix:* Ensure you are in the `dev-team-agent` directory and `<agent_dir>` (which is `app`) exists and contains `agent.py`.
2. **Error: Gemini API returns a 404**
   - *Fix:* Check your `.env` file. Ensure `GEMINI_MODEL` is set to a live model like `gemini-2.5-flash` or `gemini-2.5-flash-lite`, and NOT retired `gemini-1.5-*` models.
3. **Error: Code changes to `agent.py` or tools are not reflected in the running server**
   - *Fix (Windows):* Hot-reload is disabled due to event loop locks. Stop the server using this PowerShell command:
     `Get-Process -Id (Get-NetTCPConnection -LocalPort 18081, 8090 -ErrorAction SilentlyContinue).OwningProcess | Stop-Process -Force`
     Then relaunch with `make playground`.

## Push to GitHub

1. Create a new repo at https://github.com/new
   - Name: dev-team-agent
   - Visibility: Public or Private
   - Do NOT initialize with README (you already have one)

2. In your terminal, navigate into your project folder:
   ```bash
   cd dev-team-agent
   git init
   git add .
   git commit -m "Initial commit: dev-team-agent ADK agent"
   git branch -M main
   git remote add origin https://github.com/<your-username>/dev-team-agent.git
   git push -u origin main
   ```

3. Verify .gitignore includes:
   ```
   .env          ← your API key — must NEVER be pushed
   .venv/
   __pycache__/
   *.pyc
   .adk/
   ```

⚠ NEVER push .env to GitHub. Your API key will be exposed publicly.

## Assets
The workflow architecture and project banner assets can be found below:
- **Workflow Diagram:** ![Architecture Diagram](assets/architecture_diagram.png)
- **Cover Banner:** ![Cover Page Banner](assets/cover_page_banner.png)

## Demo Script
Refer to [DEMO_SCRIPT.txt](DEMO_SCRIPT.txt) for a complete spoken narration guide.
