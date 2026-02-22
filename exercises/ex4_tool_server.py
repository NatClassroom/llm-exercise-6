"""
Exercise 4 — Build a Unit Converter MCP Server
================================================
PROBLEM:
  You've seen how to USE MCP servers.  Now build one yourself!

YOUR TASK:
  Implement an MCP server with tools for unit conversion:
    - convert_temperature(value, from_unit, to_unit)
    - convert_distance(value, from_unit, to_unit)
    - convert_weight(value, from_unit, to_unit)

  Then the test code below will connect to your server and call the tools.

Run:  uv run python exercises/ex4_tool_server.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP

# ── YOUR SERVER ───────────────────────────────────────────────────────────
# This server will be saved to a temp file and started as a subprocess.
# Implement the three tool handlers below.

SERVER_CODE = '''
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Unit Converter")


@mcp.tool()
def convert_temperature(value: float, from_unit: str, to_unit: str) -> str:
    """Convert temperature between Celsius, Fahrenheit, and Kelvin.

    Args:
        value: The temperature value to convert.
        from_unit: Source unit — one of 'celsius', 'fahrenheit', 'kelvin'.
        to_unit: Target unit — one of 'celsius', 'fahrenheit', 'kelvin'.
    """
    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement convert_temperature")


@mcp.tool()
def convert_distance(value: float, from_unit: str, to_unit: str) -> str:
    """Convert distance between meters, kilometers, miles, and feet.

    Args:
        value: The distance value to convert.
        from_unit: Source unit — one of 'meters', 'kilometers', 'miles', 'feet'.
        to_unit: Target unit — one of 'meters', 'kilometers', 'miles', 'feet'.
    """
    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement convert_distance")


@mcp.tool()
def convert_weight(value: float, from_unit: str, to_unit: str) -> str:
    """Convert weight between kilograms, pounds, ounces, and grams.

    Args:
        value: The weight value to convert.
        from_unit: Source unit — one of 'kilograms', 'pounds', 'ounces', 'grams'.
        to_unit: Target unit — one of 'kilograms', 'pounds', 'ounces', 'grams'.
    """
    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement convert_weight")


if __name__ == "__main__":
    mcp.run()
'''


# ── Test client (provided — do NOT modify) ────────────────────────────────

import tempfile

async def main():
    # Write server code to a temp file and start it
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False
    ) as f:
        f.write(SERVER_CODE)
        server_path = f.name

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[server_path],
    )

    print("=" * 60)
    print("UNIT CONVERTER MCP SERVER")
    print("=" * 60)

    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("Connected to your server!\n")

                # List tools
                tools = await session.list_tools()
                print(f"Tools found: {len(tools.tools)}")
                for t in tools.tools:
                    print(f"  {t.name}: {t.description}")

                # Test temperature conversions
                print(f"\n{'─' * 40}")
                print("Temperature conversions:")
                tests = [
                    ("convert_temperature", {"value": 100, "from_unit": "celsius", "to_unit": "fahrenheit"}, "212"),
                    ("convert_temperature", {"value": 32, "from_unit": "fahrenheit", "to_unit": "celsius"}, "0"),
                    ("convert_temperature", {"value": 0, "from_unit": "celsius", "to_unit": "kelvin"}, "273.15"),
                ]
                for tool_name, args, expected in tests:
                    result = await session.call_tool(tool_name, args)
                    text = result.content[0].text
                    status = "✓" if expected in text else "✗"
                    print(f"  {status} {args['value']} {args['from_unit']} → {args['to_unit']}: {text}")

                # Test distance conversions
                print(f"\n{'─' * 40}")
                print("Distance conversions:")
                tests = [
                    ("convert_distance", {"value": 1, "from_unit": "miles", "to_unit": "kilometers"}, "1.609"),
                    ("convert_distance", {"value": 1000, "from_unit": "meters", "to_unit": "kilometers"}, "1"),
                    ("convert_distance", {"value": 1, "from_unit": "feet", "to_unit": "meters"}, "0.3048"),
                ]
                for tool_name, args, expected in tests:
                    result = await session.call_tool(tool_name, args)
                    text = result.content[0].text
                    status = "✓" if expected in text else "✗"
                    print(f"  {status} {args['value']} {args['from_unit']} → {args['to_unit']}: {text}")

                # Test weight conversions
                print(f"\n{'─' * 40}")
                print("Weight conversions:")
                tests = [
                    ("convert_weight", {"value": 1, "from_unit": "kilograms", "to_unit": "pounds"}, "2.2"),
                    ("convert_weight", {"value": 16, "from_unit": "ounces", "to_unit": "pounds"}, "1"),
                    ("convert_weight", {"value": 1000, "from_unit": "grams", "to_unit": "kilograms"}, "1"),
                ]
                for tool_name, args, expected in tests:
                    result = await session.call_tool(tool_name, args)
                    text = result.content[0].text
                    status = "✓" if expected in text else "✗"
                    print(f"  {status} {args['value']} {args['from_unit']} → {args['to_unit']}: {text}")

    except Exception as e:
        print(f"\nError: {e}")
        print("Make sure you've implemented all three tool handlers!")

    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS:")
    print("  1. How did you handle invalid unit combinations?")
    print("  2. What's the advantage of MCP vs just defining Python functions?")
    print("  3. Could you add more conversion types without changing the client?")
    print("  4. How would you add input validation (negative Kelvin, etc.)?")
    print("=" * 60)


asyncio.run(main())
