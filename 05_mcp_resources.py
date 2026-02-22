"""
Script 05 — MCP Resources and Prompts
=======================================
MCP servers can expose more than tools.  They also support:
  - Resources: data the LLM can read (like files, database rows, etc.)
  - Prompts: reusable prompt templates the client can fill in

This script connects to the data_server which exposes all three.

Run:  uv run python 05_mcp_resources.py
"""

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

DATA_SERVER = str(Path(__file__).parent / "servers" / "data_server.py")


async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[DATA_SERVER],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("Connected to Data Server!\n")

            # ── 1. List and read resources ────────────────────────────
            print("=" * 60)
            print("1. RESOURCES — data the server exposes")
            print("=" * 60)

            resources = await session.list_resources()
            print(f"\nAvailable resources ({len(resources.resources)}):")
            for r in resources.resources:
                print(f"  {r.uri}  —  {r.description}")

            # Read the schema resource
            print("\nReading data://schema:")
            content = await session.read_resource("data://schema")
            print(f"  {content.contents[0].text}")

            # Read the country list
            print("\nReading data://countries:")
            content = await session.read_resource("data://countries")
            countries = content.contents[0].text
            print(f"  {countries[:200]}...")

            # ── 2. Resource templates ─────────────────────────────────
            print("\n" + "=" * 60)
            print("2. RESOURCE TEMPLATES — parameterized resources")
            print("=" * 60)

            templates = await session.list_resource_templates()
            print(f"\nResource templates ({len(templates.resourceTemplates)}):")
            for t in templates.resourceTemplates:
                print(f"  {t.uriTemplate}  —  {t.description}")

            # Read a specific country via template
            print("\nReading data://countries/Japan:")
            content = await session.read_resource("data://countries/Japan")
            print(f"  {content.contents[0].text}")

            print("\nReading data://countries/Brazil:")
            content = await session.read_resource("data://countries/Brazil")
            print(f"  {content.contents[0].text}")

            # ── 3. Prompts ────────────────────────────────────────────
            print("\n" + "=" * 60)
            print("3. PROMPTS — reusable prompt templates")
            print("=" * 60)

            prompts = await session.list_prompts()
            print(f"\nAvailable prompts ({len(prompts.prompts)}):")
            for p in prompts.prompts:
                print(f"  {p.name}: {p.description}")
                if p.arguments:
                    args = ", ".join(a.name for a in p.arguments)
                    print(f"    Arguments: {args}")

            # Get a filled prompt
            print("\nGetting prompt 'analyze_country' for Thailand:")
            prompt = await session.get_prompt(
                "analyze_country", arguments={"country": "Thailand"}
            )
            for msg in prompt.messages:
                print(f"  [{msg.role}] {msg.content.text}")

            print("\nGetting prompt 'compare_countries' for Japan vs Germany:")
            prompt = await session.get_prompt(
                "compare_countries",
                arguments={"country_a": "Japan", "country_b": "Germany"},
            )
            for msg in prompt.messages:
                print(f"  [{msg.role}] {msg.content.text}")

            # ── 4. Tools (still available too) ────────────────────────
            print("\n" + "=" * 60)
            print("4. TOOLS — the server also has tools")
            print("=" * 60)

            tools = await session.list_tools()
            print(f"\nTools ({len(tools.tools)}):")
            for tool in tools.tools:
                print(f"  {tool.name}: {tool.description}")

            # Call a tool
            result = await session.call_tool(
                "aggregate",
                {"column": "life_expectancy", "operation": "mean", "group_by": "continent"},
            )
            print(f"\n  Average life expectancy by continent:")
            print(f"  {result.content[0].text}")

            # ── 5. Tools vs Resources: when to use which ─────────────
            print("\n" + "=" * 60)
            print("5. TOOLS vs RESOURCES — when to use which")
            print("=" * 60)
            print("""
  TOOLS are for ACTIONS:
    - Computations (aggregate, calculate, transform)
    - Side effects (create, update, delete)
    - The LLM decides when/how to call them

  RESOURCES are for DATA:
    - Static or semi-static information
    - Context the LLM needs to do its job
    - The client/user decides when to load them

  PROMPTS are for TEMPLATES:
    - Reusable instructions for common tasks
    - Pre-built workflows the user can trigger
    - Standardize how the LLM approaches a problem
""")

    print("=" * 60)
    print("KEY TAKEAWAY")
    print("  MCP is more than tools — it's a full context protocol.")
    print("  Resources provide data, prompts provide templates,")
    print("  and tools provide actions. Together they give LLMs")
    print("  everything they need to work with external systems.")
    print("=" * 60)


asyncio.run(main())
