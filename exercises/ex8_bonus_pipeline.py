"""
Exercise 8 (Bonus) — Full Data Analysis Pipeline
==================================================
PROBLEM:
  Real data analysis is multi-step: fetch data → clean → analyze →
  visualize → report.  Can the agent handle a full pipeline?

YOUR TASK:
  Build a pipeline agent that:
    1. Fetches data via MCP
    2. Cleans/transforms it with code execution
    3. Runs analysis with code execution
    4. Generates a summary report

  This is the capstone exercise — bring everything together.

Run:  uv run python exercises/ex8_bonus_pipeline.py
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


async def run_pipeline_agent(task_description: str, max_steps: int = 15) -> str:
    """Multi-step pipeline agent: fetch → clean → analyze → report.

    TODO: Implement this function.

    This is similar to Exercise 7 but with a more structured approach.
    The agent should follow a pipeline:
      1. FETCH:   Use MCP tools to gather the relevant data
      2. CLEAN:   Write code to clean/transform the data if needed
      3. ANALYZE: Write code to perform the requested analysis
      4. REPORT:  Synthesize findings into a clear report

    HINTS:
    - The system prompt should guide the agent through the pipeline steps
    - Give the agent both MCP tools AND a run_python code execution tool
    - You might structure the system prompt to say:
      "Follow these steps: 1) Fetch data using the data tools,
       2) Write and run Python code to analyze it,
       3) Provide a comprehensive report"
    - For bonus points: have the agent generate a chart as part of the pipeline

    Args:
        task_description: What analysis to perform.
        max_steps: Maximum agent loop iterations.

    Returns:
        The agent's final report.
    """
    print(f"\n{'─' * 60}")
    print(f"Pipeline task: {task_description}")
    print(f"{'─' * 60}")

    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement run_pipeline_agent()")


# ── Test ──────────────────────────────────────────────────────────────────

PIPELINE_TASKS = [
    (
        "Comprehensive Economic Analysis:\n"
        "1. Fetch GDP and population data for all continents\n"
        "2. Calculate GDP per capita for each country\n"
        "3. Identify the top and bottom 5 countries by GDP per capita\n"
        "4. Calculate the Gini-like spread (ratio of max to min) per continent\n"
        "5. Write a summary report with key findings"
    ),
    (
        "Development Index Analysis:\n"
        "1. Fetch life expectancy, literacy rate, and GDP per capita data\n"
        "2. Create a simple development index: (normalized life_exp + "
        "normalized literacy + normalized GDP_per_capita) / 3\n"
        "3. Rank all countries by this index\n"
        "4. Identify which continent has the best average development index\n"
        "5. Report the findings"
    ),
]

print("=" * 60)
print("FULL DATA ANALYSIS PIPELINE")
print("=" * 60)

for task in PIPELINE_TASKS:
    try:
        asyncio.run(run_pipeline_agent(task))
    except NotImplementedError:
        print("  ❌ Not implemented yet!")
        break

print("\n" + "=" * 60)
print("REFLECTION QUESTIONS:")
print("  1. How many steps did the agent take?  Could it be more efficient?")
print("  2. Did the agent follow the pipeline in order, or did it improvise?")
print("  3. How would you handle a pipeline where step 3 depends on step 1")
print("     but not step 2?  (Parallel execution?)")
print("  4. What's the difference between this structured pipeline and just")
print("     asking the agent an open-ended question?")
print("  5. How would you make the pipeline RESUMABLE if it fails mid-way?")
print("=" * 60)
