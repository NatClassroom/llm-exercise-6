"""
Exercise 7 — Code Execution + MCP Combined
============================================
PROBLEM:
  MCP gives the agent access to external data.  Code execution gives it
  the ability to analyze data.  Combining BOTH creates a powerful agent
  that can fetch data via MCP and crunch it with code.

YOUR TASK:
  Build an agent that has:
    - MCP tools (from data_server) to query the world_stats dataset
    - A run_python tool to execute code for analysis
  The agent should fetch data via MCP, then write code to analyze it.

Run:  uv run python exercises/ex7_code_and_mcp.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from utils import GENERATION_MODEL, execute_code, generate, get_client

gemini = get_client()

DATA_SERVER = str(Path(__file__).parent.parent / "servers" / "data_server.py")


def mcp_tool_to_gemini_declaration(tool) -> types.FunctionDeclaration:
    """Convert an MCP tool schema to a Gemini FunctionDeclaration."""
    properties = {}
    required = tool.inputSchema.get("required", [])
    for name, schema in tool.inputSchema.get("properties", {}).items():
        prop = {"type": schema.get("type", "string").upper()}
        if "description" in schema:
            prop["description"] = schema["description"]
        properties[name] = prop
    return types.FunctionDeclaration(
        name=tool.name,
        description=tool.description or tool.name,
        parameters={"type": "OBJECT", "properties": properties, "required": required},
    )


async def run_combined_agent(question: str, max_steps: int = 10) -> str:
    """Agent with BOTH MCP data tools AND code execution.

    TODO: Implement this function.

    Steps:
      1. Connect to the data_server MCP server
      2. Collect MCP tools and convert to Gemini declarations
      3. Add a run_python tool (as a Gemini function declaration) for code execution
      4. Build the agent loop that can handle BOTH types of tool calls:
         - MCP tool calls → route to the MCP session
         - run_python calls → use execute_code() from utils
      5. The agent should be able to:
         - Fetch data via MCP tools
         - Write and run Python code to analyze that data
         - Combine results into a final answer

    HINTS:
    - You need to handle two kinds of function calls differently:
      MCP calls go to session.call_tool(), run_python goes to execute_code()
    - The system prompt should explain that the agent has BOTH data tools
      and a code execution tool
    - For complex analysis, the agent might: (1) fetch data via MCP,
      (2) write code that processes the fetched data, (3) return analysis

    Args:
        question: The question to answer.
        max_steps: Maximum agent loop iterations.

    Returns:
        The agent's final answer.
    """
    print(f"\n{'─' * 60}")
    print(f"Question: {question}")
    print(f"{'─' * 60}")

    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement run_combined_agent()")


# ── Test ──────────────────────────────────────────────────────────────────

TEST_QUESTIONS = [
    # Fetch data via MCP, analyze with code
    (
        "Get the statistics for GDP across all countries, then write Python code "
        "to calculate how many standard deviations Japan's GDP is from the mean."
    ),
    # MCP for data, code for computation
    (
        "Search for all European countries, then write code to rank them "
        "by GDP per capita (GDP / population) and show the top 5."
    ),
    # Complex: multiple MCP calls + code
    (
        "Compare the CO2 emissions of China and the United States.  "
        "Then write code to calculate what percentage of the global total "
        "(sum of all countries) each one represents."
    ),
]

print("=" * 60)
print("COMBINED: CODE EXECUTION + MCP")
print("=" * 60)

for q in TEST_QUESTIONS:
    try:
        asyncio.run(run_combined_agent(q))
    except NotImplementedError:
        print("  ❌ Not implemented yet!")
        break

print("\n" + "=" * 60)
print("REFLECTION QUESTIONS:")
print("  1. When did the agent use MCP vs code execution?  Was the choice sensible?")
print("  2. Could the agent have done everything with just code execution")
print("     (loading the CSV directly)?  What's the advantage of MCP?")
print("  3. How does the system prompt influence which tool the agent picks?")
print("  4. What would happen if you added MORE MCP servers to this agent?")
print("=" * 60)
