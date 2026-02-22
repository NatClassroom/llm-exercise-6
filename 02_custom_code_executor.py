"""
Script 02 — Custom Code Executor
==================================
Gemini's built-in executor is sandboxed: no file I/O, no pip packages.
Here we build our OWN executor using subprocess and wire it up as a
Gemini function-calling tool so the model can write code, we run it
locally, and feed the output back.

Why custom?  Full library access (pandas, matplotlib, numpy), file I/O,
and persistent state.  The tradeoff: we must handle safety ourselves.

Run:  uv run python 02_custom_code_executor.py
"""

from google.genai import types

from utils import GENERATION_MODEL, execute_code, generate, get_client

client = get_client()

# ── 1. Test the executor directly ─────────────────────────────────────────

print("=" * 60)
print("1. TESTING execute_code() DIRECTLY")
print("=" * 60)

result = execute_code("print('Hello from subprocess!')")
print(f"  stdout:  {result['stdout'].strip()}")
print(f"  stderr:  {result['stderr'].strip()}")
print(f"  success: {result['success']}")

result = execute_code("import math; print(math.factorial(20))")
print(f"\n  factorial(20) = {result['stdout'].strip()}")

# Error case
result = execute_code("print(1/0)")
print(f"\n  Division by zero stderr:\n    {result['stderr'].strip()}")
print(f"  success: {result['success']}")

# Timeout case
result = execute_code("import time; time.sleep(30)", timeout=2)
print(f"\n  Timeout stderr:\n    {result['stderr'].strip()}")

# ── 2. Register as a Gemini function-calling tool ────────────────────────
# We define a tool that accepts a code string.  The model will generate
# the code, and we'll execute it and return the result.

print("\n" + "=" * 60)
print("2. REGISTER AS GEMINI TOOL")
print("=" * 60)


def run_python(code: str) -> str:
    """Execute Python code and return the output.

    Write complete Python scripts that print their results to stdout.
    Available libraries: math, numpy, pandas, matplotlib, json, csv, datetime.

    Args:
        code: Python source code to execute.
    """
    result = execute_code(code, timeout=15)
    if result["success"]:
        output = result["stdout"]
        return output if output.strip() else "(code ran successfully, no output)"
    else:
        return f"ERROR:\n{result['stderr']}"


TOOLS = [run_python]
TOOL_MAP = {"run_python": run_python}

# ── 3. Agent loop: model generates code → we run → return output ─────────

print("\nThe agent loop works like this:")
print("  User question → LLM writes code → we execute → return output → LLM answers")


def run_code_agent(question: str, max_steps: int = 5) -> str:
    """Agent that can write and execute Python code to answer questions."""
    print(f"\n{'─' * 60}")
    print(f"Question: {question}")
    print(f"{'─' * 60}")

    contents = [types.Content(role="user", parts=[types.Part(text=question)])]
    config = types.GenerateContentConfig(
        system_instruction=(
            "You are a helpful assistant that solves problems by writing and "
            "running Python code.  Use the run_python tool to execute code.  "
            "Always print results so they appear in stdout.  After seeing the "
            "output, provide a clear final answer to the user."
        ),
        tools=TOOLS,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        ),
    )

    for step in range(max_steps):
        response = generate(client, contents=contents, config=config)

        # If no tool calls, the model is done
        if not response.function_calls:
            print(f"\n  Final answer:\n    {response.text.strip()}")
            return response.text

        # Execute each tool call
        contents.append(response.candidates[0].content)
        fn_parts = []

        for fc in response.function_calls:
            print(f"\n  Step {step + 1}: model calls {fc.name}")
            print(f"  Code:\n    " + fc.args["code"].replace("\n", "\n    "))

            result = TOOL_MAP[fc.name](**fc.args)
            print(f"  Output:\n    " + result.replace("\n", "\n    "))

            fn_parts.append(
                types.Part.from_function_response(
                    name=fc.name, response={"result": result},
                )
            )

        contents.append(types.Content(role="user", parts=fn_parts))

    return "(max steps reached)"


# ── 4. Demo: multi-step problem solving ──────────────────────────────────

print("\n" + "=" * 60)
print("3. AGENT SOLVES PROBLEMS BY WRITING CODE")
print("=" * 60)

run_code_agent(
    "Generate the first 20 Fibonacci numbers, then find which ones are also prime."
)

print("\n" + "=" * 60)
print("4. MULTI-STEP: AGENT USES NUMPY")
print("=" * 60)

run_code_agent(
    "Create a 5x5 matrix of random integers between 1 and 100, "
    "then find its determinant, eigenvalues, and the sum of each row."
)

print("\n" + "=" * 60)
print("5. ERROR RECOVERY")
print("=" * 60)

run_code_agent(
    "Calculate the standard deviation of this list: [23, 45, 12, 67, 34, 89, 56]. "
    "Do it from scratch without using numpy or statistics — implement the formula yourself."
)

print("\n" + "=" * 60)
print("KEY TAKEAWAY")
print("  Custom executors give full library access but need sandboxing.")
print("  The agent loop: LLM writes code → we run → return output → LLM reasons.")
print("  Next: we'll use this pattern to build a data analysis agent.")
print("=" * 60)
