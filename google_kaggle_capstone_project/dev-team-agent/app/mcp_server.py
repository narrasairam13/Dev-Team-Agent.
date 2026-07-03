import os
import subprocess
import sys
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Dev Team File and Test Tools")

# Define the workspace directory (which is the dev-team-agent project root)
WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def safe_path(relative_path: str) -> str:
    """Resolve and validate path is within the workspace directory."""
    full_path = os.path.abspath(os.path.join(WORKSPACE_DIR, relative_path))
    if not full_path.startswith(WORKSPACE_DIR):
        raise ValueError(f"Access denied: {relative_path} is outside workspace.")
    return full_path

@mcp.tool()
def read_file_content(file_path: str) -> str:
    """Read the content of a file within the workspace.

    Args:
        file_path: Relative path to the file from the project root.
    """
    try:
        resolved = safe_path(file_path)
        if not os.path.exists(resolved):
            return f"Error: File not found at {file_path}"
        with open(resolved, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

@mcp.tool()
def write_file_content(file_path: str, content: str) -> str:
    """Write or overwrite the content of a file within the workspace.

    Args:
        file_path: Relative path to the file from the project root.
        content: The text content to write to the file.
    """
    try:
        resolved = safe_path(file_path)
        os.makedirs(os.path.dirname(resolved), exist_ok=True)
        with open(resolved, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Success: File written to {file_path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

@mcp.tool()
def run_python_tests(test_file_path: str) -> str:
    """Run pytest on a specified test file within the workspace and return the output.

    Args:
        test_file_path: Relative path to the test file from the project root.
    """
    try:
        resolved = safe_path(test_file_path)
        if not os.path.exists(resolved):
            return f"Error: Test file not found at {test_file_path}"
        
        # Run pytest via subprocess using current python interpreter
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-v", resolved],
            capture_output=True,
            text=True,
            cwd=WORKSPACE_DIR
        )
        
        output = f"Exit Code: {result.returncode}\n\nSTDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}"
        return output
    except Exception as e:
        return f"Error running tests: {str(e)}"

if __name__ == "__main__":
    # Stdio transport is default for FastMCP
    mcp.run(transport="stdio")
