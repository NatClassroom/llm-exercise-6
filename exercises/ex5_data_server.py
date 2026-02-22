"""
Exercise 5 — Build a Data Query MCP Server
============================================
PROBLEM:
  The provided data_server.py has basic tools.  Build a more capable
  version with richer query capabilities.

YOUR TASK:
  Implement three MCP tools that query the world_stats.csv dataset:
    - search_countries(query, column) — flexible search
    - get_statistics(column, continent) — descriptive statistics
    - compare_countries(country_a, country_b) — side-by-side comparison

Run:  uv run python exercises/ex5_data_server.py
"""

import asyncio
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

CSV_PATH = str(Path(__file__).parent.parent / "data" / "world_stats.csv")

# ── YOUR SERVER ───────────────────────────────────────────────────────────

SERVER_CODE = '''
import pandas as pd
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Data Query Server")

CSV_PATH = "{csv_path}"
df = pd.read_csv(CSV_PATH)


@mcp.tool()
def search_countries(query: str, column: str = "country") -> str:
    """Search for countries, with optional column filter.

    If column is 'country', do a name search (substring match).
    If column is 'continent', filter by continent.
    If column is a numeric column, interpret query as a threshold
    and return countries where column > threshold.

    Examples:
      search_countries("asia", "continent") → all Asian countries
      search_countries("80", "life_expectancy") → countries with life_exp > 80
      search_countries("united", "country") → countries with 'united' in name

    Args:
        query: Search term or numeric threshold.
        column: Column to search/filter on.
    """
    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement search_countries")


@mcp.tool()
def get_statistics(column: str, continent: str = "") -> str:
    """Get descriptive statistics for a numeric column.

    Returns: count, mean, std, min, 25%, 50%, 75%, max.
    If continent is provided, filter to that continent first.

    Args:
        column: Numeric column name (e.g. 'gdp_billion_usd', 'life_expectancy').
        continent: Optional continent to filter by.
    """
    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement get_statistics")


@mcp.tool()
def compare_countries(country_a: str, country_b: str) -> str:
    """Compare two countries side-by-side across all metrics.

    Returns a formatted comparison showing each metric for both countries
    and which one is higher.

    Args:
        country_a: First country name.
        country_b: Second country name.
    """
    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement compare_countries")


if __name__ == "__main__":
    mcp.run()
'''.replace("{csv_path}", CSV_PATH)


# ── Test client (provided — do NOT modify) ────────────────────────────────

async def main():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(SERVER_CODE)
        server_path = f.name

    server_params = StdioServerParameters(
        command=sys.executable, args=[server_path],
    )

    print("=" * 60)
    print("DATA QUERY MCP SERVER")
    print("=" * 60)

    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("Connected!\n")

                tools = await session.list_tools()
                print(f"Tools: {[t.name for t in tools.tools]}\n")

                # Test search_countries
                print("─" * 40)
                print("search_countries tests:")

                result = await session.call_tool(
                    "search_countries", {"query": "united", "column": "country"}
                )
                print(f"  'united' in country: {result.content[0].text[:200]}")

                result = await session.call_tool(
                    "search_countries", {"query": "Asia", "column": "continent"}
                )
                print(f"  continent=Asia: {result.content[0].text[:200]}")

                result = await session.call_tool(
                    "search_countries", {"query": "80", "column": "life_expectancy"}
                )
                print(f"  life_expectancy > 80: {result.content[0].text[:200]}")

                # Test get_statistics
                print(f"\n{'─' * 40}")
                print("get_statistics tests:")

                result = await session.call_tool(
                    "get_statistics", {"column": "gdp_billion_usd"}
                )
                print(f"  GDP stats (all): {result.content[0].text[:200]}")

                result = await session.call_tool(
                    "get_statistics", {"column": "life_expectancy", "continent": "Europe"}
                )
                print(f"  Life exp stats (Europe): {result.content[0].text[:200]}")

                # Test compare_countries
                print(f"\n{'─' * 40}")
                print("compare_countries tests:")

                result = await session.call_tool(
                    "compare_countries", {"country_a": "Japan", "country_b": "Germany"}
                )
                print(f"  Japan vs Germany:\n{result.content[0].text}")

    except Exception as e:
        print(f"\nError: {e}")
        print("Make sure you've implemented all three tools!")

    print("\n" + "=" * 60)
    print("REFLECTION QUESTIONS:")
    print("  1. How did you handle edge cases (invalid columns, missing countries)?")
    print("  2. What format did you choose for the comparison output?  Why?")
    print("  3. How could you add sorting or top-N functionality?")
    print("  4. What tools would you add to make this server more useful?")
    print("=" * 60)


asyncio.run(main())
