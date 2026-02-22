"""
Exercise 2 — Chart Generation
===============================
PROBLEM:
  Data is easier to understand with visualizations.  Can the agent write
  matplotlib code that generates charts and saves them as PNG files?

YOUR TASK:
  Build an agent that takes a chart description, writes matplotlib code,
  executes it, and saves the result as a PNG file.

Run:  uv run python exercises/ex2_visualization.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from google.genai import types

from utils import GENERATION_MODEL, execute_code, generate, get_client

client = get_client()

OUTPUT_DIR = Path(__file__).parent.parent
CSV_PATH = Path(__file__).parent.parent / "data" / "world_stats.csv"


def generate_chart(description: str, output_filename: str = "chart.png") -> str:
    """Agent that writes matplotlib code to generate a chart.

    TODO: Implement this function.

    The flow:
      1. Send the description to Gemini with a system prompt that says:
         - Write matplotlib code to create the requested chart
         - Save the chart to the given output path (use plt.savefig())
         - Use the world_stats.csv dataset at the given path
         - Make the chart clear, well-labeled, and visually appealing
      2. Execute the generated code using execute_code()
      3. If success → return the path to the saved PNG
      4. If error → retry (you can reuse the self-debugging pattern from Ex 1)

    HINTS:
    - Tell the model the EXACT file path to save to (e.g. f"{OUTPUT_DIR}/{output_filename}")
    - Tell the model the CSV path so it can load the data
    - The model should use plt.savefig() NOT plt.show()
    - Use plt.tight_layout() to avoid clipped labels
    - You might want to add "import matplotlib; matplotlib.use('Agg')"
      to avoid display issues in headless environments

    Args:
        description: What chart to create.
        output_filename: Filename for the saved PNG.

    Returns:
        Path to the saved chart file, or error message.
    """
    output_path = OUTPUT_DIR / output_filename

    def run_python(code: str) -> str:
        """Execute Python code and return the output.

        Available libraries: matplotlib, pandas, numpy.
        Save charts with plt.savefig(). Do NOT use plt.show().
        The world_stats.csv is at: {csv_path}
        Save output to: {output_path}

        Args:
            code: Python source code to execute.
        """
        result = execute_code(code, timeout=30)
        if result["success"]:
            output = result["stdout"]
            return output if output.strip() else "(code ran successfully, no output)"
        else:
            return f"ERROR:\n{result['stderr']}"

    run_python.__doc__ = run_python.__doc__.format(
        csv_path=CSV_PATH, output_path=output_path
    )

    print(f"\n{'─' * 60}")
    print(f"Chart: {description}")
    print(f"Output: {output_path}")
    print(f"{'─' * 60}")

    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement generate_chart()")


# ── Test your implementation ───────────────────────────────────────────────

CHART_REQUESTS = [
    (
        "Bar chart of the top 10 countries by GDP, with country names on "
        "the x-axis and GDP in billions on the y-axis. Use a blue color scheme.",
        "chart_gdp_top10.png",
    ),
    (
        "Scatter plot of GDP per capita (x-axis) vs life expectancy (y-axis) "
        "for all countries. Color the dots by continent. Add a title and legend.",
        "chart_gdp_vs_life.png",
    ),
    (
        "Horizontal bar chart showing average literacy rate by continent. "
        "Sort from highest to lowest. Add value labels on the bars.",
        "chart_literacy_by_continent.png",
    ),
]

print("=" * 60)
print("CHART GENERATION AGENT")
print("=" * 60)

for desc, filename in CHART_REQUESTS:
    try:
        result = generate_chart(desc, filename)
        print(f"\nResult: {result}")
    except NotImplementedError:
        print("  ❌ Not implemented yet!")

print("\n" + "=" * 60)
print("REFLECTION QUESTIONS:")
print("  1. Did the charts look good?  What would you change?")
print("  2. How did you handle errors in the matplotlib code?")
print("  3. What chart types are hard for the LLM to generate?  Why?")
print("  4. How could you give the model feedback on chart QUALITY")
print("     (not just whether the code ran)?")
print("=" * 60)
