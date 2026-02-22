"""
MCP Data Server — exposes the world_stats.csv dataset via MCP tools,
resources, and prompts.

Tools:  search_countries, get_country, aggregate
Resources:  data://countries, data://countries/{name}
Prompts:  analyze_country, compare_countries

Run standalone:  uv run python servers/data_server.py
"""

from pathlib import Path

import pandas as pd
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Data Server")

CSV_PATH = Path(__file__).parent.parent / "data" / "world_stats.csv"
_df = pd.read_csv(CSV_PATH)


# ── Tools ─────────────────────────────────────────────────────────────────

@mcp.tool()
def search_countries(query: str) -> str:
    """Search for countries by name (case-insensitive substring match).

    Args:
        query: Search string to match against country names.
    """
    matches = _df[_df["country"].str.contains(query, case=False, na=False)]
    if matches.empty:
        return f"No countries found matching '{query}'."
    return matches.to_string(index=False)


@mcp.tool()
def get_country(name: str) -> str:
    """Get all statistics for a specific country.

    Args:
        name: Exact country name (case-insensitive).
    """
    row = _df[_df["country"].str.lower() == name.lower()]
    if row.empty:
        return f"Country '{name}' not found."
    return row.to_string(index=False)


@mcp.tool()
def aggregate(column: str, operation: str, group_by: str = "") -> str:
    """Compute an aggregate statistic on a column, optionally grouped.

    Args:
        column: Column name to aggregate (e.g. 'population_millions', 'gdp_billion_usd').
        operation: One of 'mean', 'sum', 'min', 'max', 'count'.
        group_by: Optional column to group by (e.g. 'continent').
    """
    if column not in _df.columns:
        return f"Column '{column}' not found. Available: {', '.join(_df.columns)}"
    if operation not in ("mean", "sum", "min", "max", "count"):
        return "Operation must be one of: mean, sum, min, max, count"

    if group_by:
        if group_by not in _df.columns:
            return f"Group-by column '{group_by}' not found."
        result = _df.groupby(group_by)[column].agg(operation)
        return result.to_string()
    else:
        result = getattr(_df[column], operation)()
        return f"{operation}({column}) = {result}"


# ── Resources ─────────────────────────────────────────────────────────────

@mcp.resource("data://countries")
def list_countries() -> str:
    """List all countries in the dataset."""
    return ", ".join(_df["country"].tolist())


@mcp.resource("data://countries/{name}")
def country_detail(name: str) -> str:
    """Get details for a specific country."""
    row = _df[_df["country"].str.lower() == name.lower()]
    if row.empty:
        return f"Country '{name}' not found."
    record = row.iloc[0]
    lines = [f"{col}: {record[col]}" for col in _df.columns]
    return "\n".join(lines)


@mcp.resource("data://schema")
def dataset_schema() -> str:
    """Get the dataset schema (column names and types)."""
    lines = [f"  {col}: {_df[col].dtype}" for col in _df.columns]
    return f"Columns ({len(_df)} rows):\n" + "\n".join(lines)


# ── Prompts ───────────────────────────────────────────────────────────────

@mcp.prompt()
def analyze_country(country: str) -> str:
    """Generate a prompt to analyze a specific country's statistics.

    Args:
        country: The country to analyze.
    """
    return (
        f"Using the data tools available, retrieve all statistics for {country} "
        f"and provide a comprehensive analysis including:\n"
        f"1. Economic indicators (GDP, GDP per capita)\n"
        f"2. Demographic indicators (population, life expectancy, literacy)\n"
        f"3. How it compares to the continental average\n"
        f"4. Notable strengths and areas for improvement"
    )


@mcp.prompt()
def compare_countries(country_a: str, country_b: str) -> str:
    """Generate a prompt to compare two countries.

    Args:
        country_a: First country.
        country_b: Second country.
    """
    return (
        f"Compare {country_a} and {country_b} across all available metrics. "
        f"Use the data tools to fetch their statistics, then present:\n"
        f"1. A side-by-side comparison table\n"
        f"2. Key differences and similarities\n"
        f"3. Which country leads in each category"
    )


if __name__ == "__main__":
    mcp.run()
