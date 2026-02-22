"""
Script 03 — Data Analysis Agent
=================================
An agent that writes pandas code to answer questions about a CSV dataset.
The model sees the schema, writes analysis code, runs it, reads the output,
and gives a natural-language answer.

This shows the full power of code execution: turning an LLM into a
data analyst.

Run:  uv run python 03_data_analysis_agent.py
"""

from pathlib import Path

import pandas as pd
from google.genai import types

from utils import GENERATION_MODEL, execute_code, generate, get_client

client = get_client()

# ── 1. Load and show the dataset ─────────────────────────────────────────

CSV_PATH = Path(__file__).parent / "data" / "world_stats.csv"
df = pd.read_csv(CSV_PATH)

print("=" * 60)
print("1. DATASET: world_stats.csv")
print("=" * 60)
print(f"\nShape: {df.shape[0]} rows x {df.shape[1]} columns")
print(f"Columns: {', '.join(df.columns)}")
print(f"\nFirst 5 rows:")
print(df.head().to_string(index=False))
print(f"\nBasic stats:")
print(df.describe().round(1).to_string())

# Build a schema description for the model
SCHEMA_INFO = f"""Dataset: world_stats.csv
Location: {CSV_PATH}
Shape: {df.shape[0]} rows x {df.shape[1]} columns
Columns:
{chr(10).join(f'  - {col} ({df[col].dtype})' for col in df.columns)}

Sample values:
{df.head(3).to_string(index=False)}
"""

# ── 2. The data analysis agent ───────────────────────────────────────────


def run_python(code: str) -> str:
    """Execute Python code and return the output.

    The dataset is at: {csv_path}
    Available libraries: pandas, numpy, matplotlib, math, json, csv.
    Always print results to stdout.

    Args:
        code: Python source code to execute.
    """
    result = execute_code(code, timeout=15)
    if result["success"]:
        output = result["stdout"]
        return output if output.strip() else "(code ran successfully, no output)"
    else:
        return f"ERROR:\n{result['stderr']}"


# Patch the docstring with the actual path
run_python.__doc__ = run_python.__doc__.format(csv_path=CSV_PATH)

TOOLS = [run_python]
TOOL_MAP = {"run_python": run_python}


def run_data_agent(question: str, max_steps: int = 8) -> str:
    """Agent that writes pandas code to analyze the world_stats dataset."""
    print(f"\n{'─' * 60}")
    print(f"Question: {question}")
    print(f"{'─' * 60}")

    system = (
        "You are a data analysis assistant.  You answer questions about a "
        "dataset by writing and running Python code (pandas/numpy).\n\n"
        f"DATASET INFO:\n{SCHEMA_INFO}\n"
        "RULES:\n"
        "- Always use pandas to load and analyze the CSV\n"
        "- Print results clearly so the output is readable\n"
        "- If your code errors, read the error, fix the code, and retry\n"
        "- After getting results, provide a clear natural-language answer"
    )

    contents = [types.Content(role="user", parts=[types.Part(text=question)])]
    config = types.GenerateContentConfig(
        system_instruction=system,
        tools=TOOLS,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        ),
    )

    for step in range(max_steps):
        response = generate(client, contents=contents, config=config)

        if not response.function_calls:
            answer = response.text
            print(f"\n  Answer:\n    {answer.strip()}")
            return answer

        contents.append(response.candidates[0].content)
        fn_parts = []

        for fc in response.function_calls:
            print(f"\n  Step {step + 1}: executing code...")
            code = fc.args["code"]
            # Show first few lines of code
            lines = code.strip().split("\n")
            preview = "\n    ".join(lines[:6])
            if len(lines) > 6:
                preview += f"\n    ... ({len(lines) - 6} more lines)"
            print(f"  Code:\n    {preview}")

            result = TOOL_MAP[fc.name](**fc.args)
            print(f"  Output:\n    {result.strip()[:300]}")

            fn_parts.append(
                types.Part.from_function_response(
                    name=fc.name, response={"result": result},
                )
            )

        contents.append(types.Content(role="user", parts=fn_parts))

    return "(max steps reached)"


# ── 3. Demo queries ─────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("2. AGENT ANSWERS: highest average GDP per capita by continent")
print("=" * 60)

run_data_agent(
    "Which continent has the highest average GDP per capita? "
    "Show the ranking of all continents."
)

print("\n" + "=" * 60)
print("3. AGENT ANSWERS: population density comparison")
print("=" * 60)

run_data_agent(
    "Compare the average population density (population / area) of "
    "Asian countries vs European countries.  Which has higher density "
    "and by how much?"
)

print("\n" + "=" * 60)
print("4. AGENT ANSWERS: correlation analysis")
print("=" * 60)

run_data_agent(
    "Is there a correlation between GDP per capita and life expectancy? "
    "Calculate the correlation coefficient and identify any outliers."
)

print("\n" + "=" * 60)
print("5. AGENT HANDLES ERRORS")
print("=" * 60)

run_data_agent(
    "What is the average 'income' column value?  "
    "(Hint: there is no 'income' column — see how the agent recovers.)"
)

print("\n" + "=" * 60)
print("KEY TAKEAWAY")
print("  Code execution turns an LLM into a data analyst.")
print("  The model sees the schema, writes pandas code, runs it,")
print("  reads the output, and gives a natural-language answer.")
print("  Error recovery makes it robust — it can fix its own mistakes.")
print("=" * 60)
