"""
Exercise 1 — Self-Debugging Code Agent
========================================
PROBLEM:
  When an LLM writes code, it sometimes has bugs — NameErrors, off-by-one
  mistakes, wrong imports.  A human would read the error, think about what
  went wrong, and fix it.  Can we teach the agent to do the same?

YOUR TASK:
  Build an agent that writes code to answer a question.  If the code
  errors, the agent sees the error message, analyzes what went wrong,
  fixes the code, and retries — up to max_retries times.

Run:  uv run python exercises/ex1_self_debugging.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from google.genai import types

from utils import GENERATION_MODEL, execute_code, generate, get_client

client = get_client()


def run_self_debugging_agent(
    question: str, max_retries: int = 3
) -> str:
    """Agent that writes code, and if it errors, analyzes and retries.

    TODO: Implement this function.

    The flow:
      1. Send the question to Gemini with a run_python tool
      2. Execute the code the model generates
      3. If success → return the output to the model for a final answer
      4. If error → send the error back to the model and ask it to fix the code
      5. Repeat up to max_retries times
      6. If still failing after retries → return an error message

    HINTS:
    - Use execute_code() from utils to run the code
    - The model needs to see BOTH the original code AND the error message
      to fix the bug effectively
    - Your system prompt should tell the model to write code that prints
      its results to stdout
    - Track the retry count and print what's happening at each step

    Args:
        question: The problem the agent should solve by writing code.
        max_retries: Maximum number of error-fix-retry cycles.

    Returns:
        The agent's final answer (or error message if all retries failed).
    """
    print(f"\n{'─' * 60}")
    print(f"Question: {question}")
    print(f"{'─' * 60}")

    # Tool function for the model
    def run_python(code: str) -> str:
        """Execute Python code and return the output.

        Write complete Python scripts that print their results to stdout.
        Available libraries: math, numpy, pandas, json, csv, datetime.

        Args:
            code: Python source code to execute.
        """
        result = execute_code(code, timeout=15)
        if result["success"]:
            output = result["stdout"]
            return output if output.strip() else "(code ran successfully, no output)"
        else:
            return f"ERROR:\n{result['stderr']}"

    # ╔══════════════════════════════════════════════════╗
    # ║  YOUR CODE HERE — replace the line below        ║
    # ╚══════════════════════════════════════════════════╝
    raise NotImplementedError("Implement run_self_debugging_agent()")


# ── Test your implementation ───────────────────────────────────────────────

TEST_QUESTIONS = [
    # Easy — should work first try
    "What are the first 10 perfect squares?",
    # Medium — might need a retry if the model makes a mistake
    (
        "Find all prime numbers between 100 and 200.  Then compute the "
        "sum of the first 5 and the last 5 primes in that range."
    ),
    # Tricky — the model might use a wrong approach or library
    (
        "Generate a list of 20 random integers between 1 and 100 (use seed 42), "
        "sort them, then find the median and the interquartile range."
    ),
]

print("=" * 60)
print("SELF-DEBUGGING CODE AGENT")
print("=" * 60)

for q in TEST_QUESTIONS:
    try:
        answer = run_self_debugging_agent(q)
        print(f"\nFinal answer: {answer[:300]}")
    except NotImplementedError:
        print("  ❌ Not implemented yet!")

print("\n" + "=" * 60)
print("REFLECTION QUESTIONS:")
print("  1. How often did the agent need retries?  What kinds of errors?")
print("  2. Did the agent successfully fix its own bugs?")
print("  3. What would happen with max_retries=0?  max_retries=10?")
print("  4. Could you improve the error feedback to help the model fix bugs faster?")
print("=" * 60)
