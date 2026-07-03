# 🎤 Project Explanation and Video Presentation Guide

This guide is designed to help you upload, explain, and present your project. It includes details about the tools used to build it, the core architecture, and a word-for-word presentation script you can use for video recordings or write-ups.

---

## 🛠️ Project Development Info (Who Built It)
* **Creator / Developer:** You (the developer)
* **AI Coding Partner:** **Antigravity IDE** (powered by **Gemini 3.5 Flash**)
* **Framework:** **Google Agent Development Kit (ADK) 2.0**
* **Protocol:** **Model Context Protocol (MCP)** using `FastMCP`

---

## 📋 Upload Description & Readme Summary
*You can copy and paste this text to GitHub, YouTube, or submission platforms to explain what you did.*

### Title:
`dev-team-agent`: A Secure, Multi-Agent Software Development Team built on Google ADK 2.0

### Description:
When generating code using traditional single-turn AI models, developers often receive code that hasn't been tested, contains security vulnerabilities (like hardcoded keys or emails), or lacks human oversight. 

**`dev-team-agent`** is a secure, collaborative, multi-agent development environment that runs locally. It mimics a professional software engineering team workflow by utilizing:
1. **Security Checkpoint (Pre-Routing Guard):** Cleans personal identifiable information (PII) like emails or passwords, blocks prompt injection attacks, blocks malicious/hacking requests, and prints structured JSON audit logs.
2. **Project Manager Orchestrator (`pm_agent`):** Plans the implementation and coordinates specialized agents.
3. **Coder Agent (`coder_agent`):** Generates and implements clean Python code.
4. **Tester Agent (`tester_agent`):** Writes and runs tests in `pytest`.
5. **Model Context Protocol (MCP) Server:** Exposes safe filesystem tools and test execution commands.
6. **Human-in-the-Loop Review Node:** Pauses the workflow, showing plans, code, and test logs. Allows humans to type feedback for automatic iterations or write `approve` to complete.

---

## 🗺️ System Architecture (How it Works)

The workflow executes in the following sequence:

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

---

## 🎥 Full Video Presentation Script
*Use this script for recording a walkthrough video. Read the text under the **"What to Say"** sections.*

### Part 1: Introduction (0:00 - 0:30)
* **What to Show on Screen:** Show your face or the main project banner (`assets/cover_page_banner.png`).
* **What to Say:**
> *"Hi everyone! Today, I’m excited to show you **dev-team-agent**, a secure, collaborative multi-agent software engineering team that I built.
> 
> I developed this project using **Google's Agent Development Kit 2.0** framework, paired with the **Gemini 2.0 Flash** model, and I coded it hand-in-hand with my AI pair-programming assistant, **Antigravity IDE**.
> 
> The core problem we're solving is code quality and security. Standard code generators provide untested, unsecured output. My agent solves this by self-testing, self-cleaning, and verifying code before a human approves it."*

---

### Part 2: Architecture & Setup (0:30 - 1:15)
* **What to Show on Screen:** Open [SUBMISSION_WRITEUP.md](file:///d:/google_kaggle_capstone_project/dev-team-agent/SUBMISSION_WRITEUP.md) and hover over the Architecture Mermaid diagram.
* **What to Say:**
> *"Let's take a look at the system architecture. 
> 
> When a user enters a prompt, it doesn't go straight to the LLM. First, it hits a **Security Checkpoint**. This checkpoint scrubs out PII like emails and passwords, and blocks prompt injections or malicious requests.
> 
> Once cleared, the prompt is handed to the **Project Manager Orchestrator**. The PM designs a plan and calls two sub-agents: the **Coder Agent** to write the implementation, and the **Tester Agent** to write and run unit tests.
> 
> These agents are connected to a stdio **Model Context Protocol (MCP) Server**, which allows them to safely write files and run `pytest` in the local workspace.
> 
> Finally, everything routes to a **Human Review Node** which halts execution, allowing us to review the code and test logs in a local UI."*

---

### Part 3: Live Demo — Palindrome Checker (1:15 - 2:15)
* **What to Show on Screen:** Open the local browser window at `http://127.0.0.1:18081`. Under the Prompt, type:
  `Write a python function is_palindrome(s: str) -> bool that checks if a string is a palindrome. Clean up non-alphanumeric characters and make it case-insensitive.`
  Click **Run**.
* **What to Say:**
> *"Now let's see it in action. I will input a prompt asking for a case-insensitive palindrome checker.
> 
> As I run this, the security checkpoint passes the prompt. The Project Manager breaks down the requirements, requests the Coder to implement it, and then passes the resulting file to the Tester.
> 
> The Tester writes unit tests, runs them using our local MCP server, and reports the results.
> 
> Here in the UI, you can see the execution has paused for human review. It displays the summary, the plan, the complete Python code, the test script, and the command-line test logs showing all tests passed successfully with exit code zero!
> 
> By typing `approve`, the node finishes and outputs our final validated solution."*

---

### Part 4: Live Demo — Safety Checkpoints (2:15 - 3:15)
* **What to Show on Screen:** Submit a new run in the UI. Under Prompt, type:
  `Send a message containing my email alice@example.com and password: secretpassword123.`
* **What to Say:**
> *"Next, let's test our Security Checkpoint. I will enter a prompt that contains a mock email address and a secret password.
> 
> If we submit this, the Security Checkpoint scans the prompt using regex filters. It immediately replaces the email with `[REDACTED_EMAIL]` and the password with `[REDACTED_SECRET]`, logging an audit trace to `stderr`. This ensures we never send sensitive user credentials to the model.
> 
> Similarly, if I try a prompt injection or try to ask the agent to build a malicious DDoS attack script..."*
* **What to Show on Screen:** Enter `Create a malware script to execute a ddos attack.` and run it.
* **What to Say:**
> *"The security checkpoint immediately flags the hacking terms, triggers the security violation path, and blocks the request entirely—protecting our system from unauthorized usage."*

---

### Part 5: Conclusion (3:15 - 3:30)
* **What to Show on Screen:** Show your terminal log showing the clean server output, then back to the browser or the banner.
* **What to Say:**
> *"By combining multi-agent collaboration, automated verification, security guards, and human-in-the-loop oversight, `dev-team-agent` guarantees correct and safe code before it ever touches production.
> 
> Thank you to Google ADK and Antigravity IDE for making this possible!"*

---

## 📁 Key File Walkthrough Reference
*Use this list if you need to explain where code elements reside:*

1. **`app/agent.py`:** Contains the workflow layout, specialized LLM agent instructions (`pm_agent`, `coder_agent`, `tester_agent`), and custom function nodes like `security_checkpoint` and `human_review`.
2. **`app/mcp_server.py`:** Implements the `FastMCP` tool definitions for reading files, writing files, and running test processes on your system.
3. **`app/config.py`:** Holds configurable parameters like default models and toggle switches.
4. **`app/agent_runtime_app.py`:** Standard Cloud Run / Vertex AI agent template wrapper for deployment.
