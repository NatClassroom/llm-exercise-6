"""
Exercise 6 — Multi-Server Agent
=================================
PROBLEM:
  A single MCP server provides a focused set of tools.  But a capable
  agent needs tools from MULTIPLE servers — math operations from one,
  data queries from another.

YOUR TASK:
  Build an agent that connects to 2 MCP servers (math + data) and
  routes Gemini's tool calls to the correct server.

Run:  uv run python exercises/ex6_multi_server_agent.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from utils import GENERATION_MODEL, generate, get_client

gemini = get_client()

MATH_SERVER = str(Path(__file__).parent.parent / "servers" / "math_server.py")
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


async def run_multi_server_agent() -> None:
    """Connect to math + data servers and run an agent that uses both.

    TODO: Implement this function.

    Steps:
      1. Connect to BOTH MCP servers (math_server + data_server)
      2. Collect tools from both servers
      3. Convert all tools to Gemini function declarations
      4. Build a routing map: tool_name → which MCP session to call
      5. Run the agent loop:
         - Gemini receives a question and all available tools
         - When Gemini calls a tool, route it to the correct MCP server
         - Return the result and continue until Gemini gives a final answer

    HINTS:
    - You'll need TWO stdio_client contexts (nested async with)
    - Build a dict mapping tool_name → session so you can route calls
    - The agent needs a system prompt explaining it has both math and data tools
    - Some questions require BOTH servers (e.g., "What is the GDP per capita
      of Japan?" needs data lookup + division)

    Test queries to handle:
      1. "What is the square root of Japan's GDP in billions?"
         → data server to get GDP, math server to compute sqrt
      2. "Which country has higher GDP per capita: Japan or Germany?"
         → data server for both countries, math server for division + comparison
      3. "What is the total GDP of all Asian countries, divided by 1000?"
         → data server for aggregation, math server for division
    """
    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement run_multi_server_agent()")


# ── Test ──────────────────────────────────────────────────────────────────

print("=" * 60)
print("MULTI-SERVER AGENT")
print("=" * 60)

try:
    asyncio.run(run_multi_server_agent())
except NotImplementedError:
    print("  ❌ Not implemented yet!")

print("\n" + "=" * 60)
print("REFLECTION QUESTIONS:")
print("  1. How did you handle tool name collisions across servers?")
print("  2. Did the agent use both servers in a single query?")
print("  3. How would you add a third server?  Is your code extensible?")
print("  4. What happens if one server is slow or fails?")
print("=" * 60)
