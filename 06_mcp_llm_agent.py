"""
Script 06 — MCP + LLM Agent
==============================
The payoff: wire MCP tools into a Gemini agent loop.

The flow:
  1. Connect to an MCP server
  2. Convert MCP tool schemas → Gemini function declarations
  3. Gemini calls tools → we route to MCP → return results → Gemini answers

This makes tools PORTABLE — same MCP server works with Gemini, Claude,
GPT, or any other LLM.

Run:  uv run python 06_mcp_llm_agent.py
"""

import asyncio
import json
import sys
from pathlib import Path

from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from utils import GENERATION_MODEL, generate, get_client

gemini = get_client()

DATA_SERVER = str(Path(__file__).parent / "servers" / "data_server.py")


def mcp_tool_to_gemini_declaration(tool) -> types.FunctionDeclaration:
    """Convert an MCP tool schema to a Gemini FunctionDeclaration."""
    # Extract parameters from the MCP inputSchema
    properties = {}
    required = tool.inputSchema.get("required", [])

    for name, schema in tool.inputSchema.get("properties", {}).items():
        prop = {"type": schema.get("type", "string").upper()}
        if "description" in schema:
            prop["description"] = schema["description"]
        properties[name] = prop

    return types.FunctionDeclaration(
        name=tool.name,
        description=tool.description or f"Tool: {tool.name}",
        parameters={
            "type": "OBJECT",
            "properties": properties,
            "required": required,
        },
    )


async def main():
    # ── 1. Connect to the MCP server ─────────────────────────────────────
    print("=" * 60)
    print("1. CONNECTING TO MCP DATA SERVER")
    print("=" * 60)

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[DATA_SERVER],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("Connected!")

            # ── 2. Convert MCP tools → Gemini declarations ───────────
            print("\n" + "=" * 60)
            print("2. CONVERTING MCP TOOLS → GEMINI DECLARATIONS")
            print("=" * 60)

            mcp_tools = await session.list_tools()
            gemini_declarations = []
            tool_names = []

            for tool in mcp_tools.tools:
                decl = mcp_tool_to_gemini_declaration(tool)
                gemini_declarations.append(decl)
                tool_names.append(tool.name)
                print(f"  Converted: {tool.name} → Gemini FunctionDeclaration")

            gemini_tools = types.Tool(function_declarations=gemini_declarations)
            print(f"\n  Total: {len(gemini_declarations)} tools ready for Gemini")

            # ── 3. Agent loop ─────────────────────────────────────────
            async def run_mcp_agent(question: str, max_steps: int = 8) -> str:
                """Agent loop: Gemini calls tools → we route to MCP → return results."""
                print(f"\n{'─' * 60}")
                print(f"Question: {question}")
                print(f"{'─' * 60}")

                contents = [
                    types.Content(role="user", parts=[types.Part(text=question)])
                ]
                config = types.GenerateContentConfig(
                    system_instruction=(
                        "You are a data analyst assistant.  Use the available tools "
                        "to query the world statistics dataset and answer questions.  "
                        "Be precise and cite the data you find."
                    ),
                    tools=[gemini_tools],
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(
                        disable=True
                    ),
                )

                for step in range(max_steps):
                    response = generate(
                        gemini, contents=contents, config=config,
                    )

                    if not response.function_calls:
                        answer = response.text
                        print(f"\n  Answer:\n    {answer.strip()}")
                        return answer

                    contents.append(response.candidates[0].content)
                    fn_parts = []

                    for fc in response.function_calls:
                        print(f"\n  Step {step + 1}: Gemini calls → {fc.name}({fc.args})")

                        # Route to MCP server
                        result = await session.call_tool(fc.name, fc.args)
                        result_text = result.content[0].text
                        print(f"  MCP returns:\n    {result_text[:200]}")

                        fn_parts.append(
                            types.Part.from_function_response(
                                name=fc.name,
                                response={"result": result_text},
                            )
                        )

                    contents.append(
                        types.Content(role="user", parts=fn_parts)
                    )

                return "(max steps reached)"

            # ── 4. Demo queries ───────────────────────────────────────
            print("\n" + "=" * 60)
            print("3. AGENT QUERY: top 5 countries by life expectancy")
            print("=" * 60)

            await run_mcp_agent(
                "What are the top 5 countries by life expectancy in the dataset?"
            )

            print("\n" + "=" * 60)
            print("4. AGENT QUERY: continental GDP comparison")
            print("=" * 60)

            await run_mcp_agent(
                "Which continent has the highest total GDP? "
                "Show the total GDP for each continent."
            )

            print("\n" + "=" * 60)
            print("5. AGENT QUERY: specific country analysis")
            print("=" * 60)

            await run_mcp_agent(
                "Compare Japan and Germany — which has higher GDP per capita, "
                "better life expectancy, and lower CO2 emissions?"
            )

    # ── 5. The full flow ──────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("THE FULL FLOW")
    print("=" * 60)
    print("""
  User question
       │
       ▼
  Gemini (with MCP tool declarations)
       │
       ▼  ← model decides to call a tool
  MCP Client → MCP Server (data_server.py)
       │           │
       │           ▼  ← server queries pandas DataFrame
       │       result
       ▼
  Gemini (with tool results)
       │
       ▼
  Final answer to user
""")

    print("=" * 60)
    print("KEY TAKEAWAY")
    print("  MCP makes tools PORTABLE — same server works with any LLM.")
    print("  The data_server doesn't know about Gemini.")
    print("  Gemini doesn't know about MCP internals.")
    print("  The agent loop bridges them together.")
    print("=" * 60)


asyncio.run(main())
