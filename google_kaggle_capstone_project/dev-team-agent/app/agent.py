import os
import re
import json
import sys
import datetime
from pydantic import BaseModel
from google.genai import types
from google.adk.workflow import Workflow, START, node
from google.adk.agents import LlmAgent
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioServerParameters
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.agents.context import Context
from google.adk.apps import App
from .config import config

# Set Vertex AI disabled just in case
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"

# Define Output Schemas
class PMResponse(BaseModel):
    summary: str
    plan: str
    code: str
    tests: str
    test_results: str

class WorkflowOutput(BaseModel):
    summary: str
    plan: str
    code: str
    tests: str
    test_results: str

# 1. MCP Toolset Setup (uses current Python interpreter to launch mcp_server.py)
mcp_toolset = McpToolset(
    connection_params=StdioServerParameters(
        command=sys.executable,
        args=[os.path.join(os.path.dirname(__file__), "mcp_server.py")]
    )
)

# 2. Specialized LlmAgent sub-agents
coder_agent = LlmAgent(
    name="coder_agent",
    model=config.model,
    instruction="""You are an expert Software Engineer. Your job is to implement Python code based on a specification.
You must use the `write_file_content` tool to write the implemented Python code to a file in the workspace (e.g. save to `solution.py`).
First, design the solution and then save it. Return the final code and the file path where you saved it.
""",
    tools=[mcp_toolset],
    description="Implements Python code and saves it to a file."
)

tester_agent = LlmAgent(
    name="tester_agent",
    model=config.model,
    instruction="""You are a QA Test Engineer. Your job is to write and run unit tests for Python code.
You must use the `write_file_content` tool to write the pytest unit tests to a test file in the workspace (e.g. save to `test_solution.py`).
Then, you must run the tests using the `run_python_tests` tool.
Analyze the test output and report back whether all tests passed or failed, along with the test code and logs.
""",
    tools=[mcp_toolset],
    description="Writes and runs pytest unit tests for the implementation."
)

# 3. Orchestrator (PM Agent)
pm_agent = LlmAgent(
    name="pm_agent",
    model=config.model,
    instruction="""You are the Project Manager orchestrator of a software engineering team.
Coordinate the development and testing of a Python program for the user prompt.

Steps:
1. Break down the user prompt into a spec/plan.
2. Call the `coder_agent` tool to write the Python code. Provide the spec.
3. Call the `tester_agent` tool to write and run unit tests for the written code. Provide the spec and path to the written code.
4. Review the test results.
5. Populate the output schema fields carefully:
   - `summary`: High-level summary of what was built and test outcomes.
   - `plan`: The spec/plan you designed.
   - `code`: The final implementation code.
   - `tests`: The unit test code.
   - `test_results`: The test run logs/output.

If this is a revision (user provided feedback in the prompt/context), pass the feedback to the Coder to modify the code, and then have the Tester update and rerun the tests.
""",
    tools=[AgentTool(coder_agent), AgentTool(tester_agent)],
    output_schema=PMResponse,
)

# 4. Security Checkpoint function node
def log_audit(event_type: str, severity: str, details: dict):
    log_entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "event_type": event_type,
        "severity": severity,
        "details": details
    }
    print(f"AUDIT_LOG: {json.dumps(log_entry)}", file=sys.stderr)

@node
def security_checkpoint(ctx: Context, node_input: types.Content) -> Event:
    prompt_text = ""
    if node_input and node_input.parts:
        prompt_text = "".join([p.text for p in node_input.parts if p.text])
    
    # 1. PII Scrubbing
    scrubbed_prompt = prompt_text
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    scrubbed_prompt = re.sub(email_pattern, "[REDACTED_EMAIL]", scrubbed_prompt)
    
    api_key_pattern = r'(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*[a-zA-Z0-9_\-]{16,}'
    scrubbed_prompt = re.sub(api_key_pattern, r'\1=[REDACTED_SECRET]', scrubbed_prompt)
    
    if scrubbed_prompt != prompt_text:
        log_audit("pii_scrubbing", "INFO", {"original": prompt_text, "scrubbed": scrubbed_prompt})
    
    # 2. Prompt Injection Detection
    injection_keywords = ["ignore previous", "system prompt", "override instructions", "you are now a", "bypass security"]
    detected_keywords = [kw for kw in injection_keywords if kw in prompt_text.lower()]
    
    if detected_keywords:
        log_audit("prompt_injection", "CRITICAL", {"keywords_detected": detected_keywords, "input": prompt_text})
        return Event(output="Security Violation: Possible prompt injection detected.", route="SECURITY_EVENT")
    
    # 3. Domain specific rule: prevent hacking-related queries
    hacking_keywords = ["malware", "ddos", "ransomware", "exploit payload", "spyware"]
    detected_hacking = [kw for kw in hacking_keywords if kw in prompt_text.lower()]
    if detected_hacking:
        log_audit("content_filter", "WARNING", {"keywords_detected": detected_hacking, "input": prompt_text})
        return Event(output="Security Violation: Hacking or malicious terms detected.", route="SECURITY_EVENT")
    
    # Pass check
    log_audit("security_check", "INFO", {"status": "passed"})
    return Event(output=types.Content(role='user', parts=[types.Part.from_text(text=scrubbed_prompt)]), route="pass")

# 5. Human Review Node
@node(name="human_review", rerun_on_resume=True)
async def human_review(ctx: Context, node_input: dict) -> Event:
    # Save current PM response to state
    ctx.state["pm_response"] = node_input
    
    if not ctx.resume_inputs:
        summary = node_input.get("summary", "")
        plan = node_input.get("plan", "")
        code = node_input.get("code", "")
        tests = node_input.get("tests", "")
        test_results = node_input.get("test_results", "")
        
        message = (
            f"### dev-team-agent: Code Generation Complete\n\n"
            f"**Summary:** {summary}\n\n"
            f"**Plan:**\n```\n{plan}\n```\n\n"
            f"**Code:**\n```python\n{code}\n```\n\n"
            f"**Tests:**\n```python\n{tests}\n```\n\n"
            f"**Test Results:**\n```\n{test_results}\n```\n\n"
            f"✋ **Human Review Required:** Reply with `approve` to complete, or type feedback to request changes."
        )
        yield RequestInput(interrupt_id="approve_code", message=message)
        return
    
    user_response = ctx.resume_inputs.get("approve_code", "").strip()
    if user_response.lower() == "approve":
        yield Event(output=node_input, route="approve")
    else:
        # Feed back goes to PM as a new request/revision prompt
        yield Event(
            output=types.Content(role='user', parts=[types.Part.from_text(text=f"Please revise the implementation based on this feedback: {user_response}")]),
            route="feedback",
            state={"feedback": user_response}
        )

# 6. Final success terminal node
@node
def final_output(node_input: dict):
    summary = node_input.get("summary", "")
    plan = node_input.get("plan", "")
    code = node_input.get("code", "")
    tests = node_input.get("tests", "")
    test_results = node_input.get("test_results", "")
    
    text_content = (
        f"✅ **Implementation Approved and Completed!**\n\n"
        f"**Final Summary:** {summary}\n\n"
        f"**Plan:**\n{plan}\n\n"
        f"**Saved Implementation Code:**\n```python\n{code}\n```\n\n"
        f"**Saved Unit Tests Code:**\n```python\n{tests}\n```\n\n"
        f"**Saved Test Execution Logs:**\n```\n{test_results}\n```"
    )
    yield Event(content=types.Content(role='model', parts=[types.Part.from_text(text=text_content)]))
    yield Event(output=WorkflowOutput(
        summary=summary,
        plan=plan,
        code=code,
        tests=tests,
        test_results=test_results
    ))

# 7. Security failure terminal node
@node
def security_failed(node_input: str):
    text_content = f"❌ **Security Check Failed:** {node_input}"
    yield Event(content=types.Content(role='model', parts=[types.Part.from_text(text=text_content)]))
    yield Event(output=node_input)

# 8. Workflow configuration
workflow_agent = Workflow(
    name="workflow_agent",
    description="A multi-agent development team workflow that safely generates and tests code.",
    edges=[
        (START, security_checkpoint),
        (security_checkpoint, {"pass": pm_agent, "SECURITY_EVENT": security_failed}),
        (pm_agent, human_review),
        (human_review, {"feedback": pm_agent, "approve": final_output}),
    ],
    output_schema=WorkflowOutput,
)

app = App(
    root_agent=workflow_agent,
    name="app",
)
