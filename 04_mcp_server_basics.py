"""
Script 04 — MCP Server Basics
===============================
MCP (Model Context Protocol) is a standard protocol for exposing tools,
resources, and prompts to LLMs.  Instead of hardcoding tool functions in
your app, you package them as an MCP server — then ANY client can use them.

In this script we:
  1. Explain what MCP is and why it matters
  2. Look at servers/math_server.py — a simple FastMCP server
  3. Connect to it as a client (via stdio subprocess)
  4. List tools, call tools, inspect results

Run:  uv run python 04_mcp_server_basics.py
"""

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

MATH_SERVER = str(Path(__file__).parent / "servers" / "math_server.py")

# ── 1. What is MCP? ──────────────────────────────────────────────────────

print("=" * 60)
print("1. WHAT IS MCP?")
print("=" * 60)
print("""
MCP = Model Context Protocol

Problem: Every LLM app reimplements tool integrations from scratch.
         A calculator tool for ChatGPT can't be reused with Gemini.

Solution: MCP defines a standard protocol:
  - Servers expose tools, resources, and prompts
  - Clients connect and discover what's available
  - Any client works with any server (like USB for AI)

Key concepts:
  - Tool:     A function the LLM can call (e.g. "add two numbers")
  - Resource: Data the LLM can read (e.g. "list of countries")
  - Prompt:   A reusable prompt template (e.g. "analyze this data")
""")


# ── 2. Connecting to the math server ─────────────────────────────────────

async def main():
    print("=" * 60)
    print("2. CONNECTING TO THE MATH SERVER")
    print("=" * 60)

    # Start the server as a subprocess and connect via stdio
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[MATH_SERVER],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("\nConnected to MCP server!")

            # ── 3. List available tools ───────────────────────────────
            print("\n" + "=" * 60)
            print("3. LISTING TOOLS")
            print("=" * 60)

            tools = await session.list_tools()
            print(f"\nThe server exposes {len(tools.tools)} tools:\n")

            for tool in tools.tools:
                print(f"  {tool.name}: {tool.description}")
                if tool.inputSchema.get("properties"):
                    params = ", ".join(
                        f"{k}: {v.get('type', '?')}"
                        for k, v in tool.inputSchema["properties"].items()
                    )
                    print(f"    Parameters: ({params})")

            # ── 4. Calling tools ──────────────────────────────────────
            print("\n" + "=" * 60)
            print("4. CALLING TOOLS")
            print("=" * 60)

            # Simple addition
            result = await session.call_tool("add", {"a": 17, "b": 25})
            print(f"\n  add(17, 25) = {result.content[0].text}")

            # Chained operations: (3^4) then sqrt of that
            result = await session.call_tool("power", {"base": 3, "exponent": 4})
            power_val = float(result.content[0].text)
            print(f"  power(3, 4) = {power_val}")

            result = await session.call_tool("sqrt", {"number": power_val})
            print(f"  sqrt({power_val}) = {result.content[0].text}")

            # Division
            result = await session.call_tool("divide", {"a": 100, "b": 7})
            print(f"  divide(100, 7) = {result.content[0].text}")

            # Error handling: divide by zero
            print("\n  Trying divide(5, 0)...")
            result = await session.call_tool("divide", {"a": 5, "b": 0})
            print(f"  Result: {result.content[0].text}")
            print(f"  isError: {result.isError}")

            # ── 5. How tool descriptions flow ─────────────────────────
            print("\n" + "=" * 60)
            print("5. TOOL SCHEMAS (what the LLM sees)")
            print("=" * 60)

            for tool in tools.tools[:2]:
                print(f"\n  Tool: {tool.name}")
                print(f"  Description: {tool.description}")
                print(f"  Input Schema: {tool.inputSchema}")

    print("\n" + "=" * 60)
    print("KEY TAKEAWAY")
    print("  MCP separates tool IMPLEMENTATION from LLM INTEGRATION.")
    print("  The math server doesn't know about Gemini — it just exposes tools.")
    print("  Any MCP client (our script, Claude Desktop, etc.) can use them.")
    print("=" * 60)


asyncio.run(main())
