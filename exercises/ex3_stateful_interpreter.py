"""
Exercise 3 — Stateful Code Interpreter
========================================
PROBLEM:
  In Script 02, each code execution was independent — variables defined
  in one run are gone the next.  A real interpreter (like Jupyter) keeps
  state across cells.  Can we build the same thing?

YOUR TASK:
  Build a StatefulInterpreter class where variables persist across
  calls to run().  This allows multi-step computations where each step
  builds on the previous one.

Run:  uv run python exercises/ex3_stateful_interpreter.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class StatefulInterpreter:
    """A Python interpreter that maintains state across executions.

    TODO: Implement this class.

    The key idea: instead of subprocess (which starts fresh each time),
    use exec() with a persistent namespace dictionary.  Variables
    defined in one run() call should be available in the next.

    Example:
        interp = StatefulInterpreter()
        interp.run("x = 42")
        interp.run("print(x + 8)")  # Should print 50

    HINTS:
    - Use a dict as the namespace: self.namespace = {}
    - Use exec(code, self.namespace) to run code in that namespace
    - Capture stdout using io.StringIO + contextlib.redirect_stdout
    - Handle exceptions gracefully — catch them, return the error,
      but DON'T clear the namespace (so the user can fix and retry)
    - Consider: should you include common imports in the initial namespace?

    SAFETY NOTE:
    - exec() is NOT sandboxed — it can do anything Python can do
    - In production you'd use a container or subprocess jail
    - For this exercise it's fine since we're running locally
    """

    def __init__(self):
        """Initialize the interpreter with an empty (or pre-loaded) namespace.

        TODO: Set up the namespace dict.
        Optionally pre-import common modules (math, numpy, pandas, etc.)
        """
        # ╔══════════════════════════════════════════════════╗
        # ║  YOUR CODE HERE                                  ║
        # ╚══════════════════════════════════════════════════╝
        pass

    def run(self, code: str) -> dict:
        """Execute code in the persistent namespace.

        TODO: Implement this method.

        Should return a dict with:
          - "stdout": captured print output (str)
          - "stderr": error message if any (str)
          - "success": whether the code ran without error (bool)

        Args:
            code: Python source code to execute.

        Returns:
            Dict with "stdout", "stderr", "success".
        """
        # ╔══════════════════════════════════════════════════╗
        # ║  YOUR CODE HERE — replace the line below        ║
        # ╚══════════════════════════════════════════════════╝
        raise NotImplementedError("Implement StatefulInterpreter.run()")

    def get_variables(self) -> dict:
        """Return user-defined variables in the namespace.

        TODO: Implement this method.
        Filter out built-in names (those starting with '__') and modules.

        Returns:
            Dict of variable names to their values.
        """
        # ╔══════════════════════════════════════════════════╗
        # ║  YOUR CODE HERE — replace the line below        ║
        # ╚══════════════════════════════════════════════════╝
        raise NotImplementedError("Implement get_variables()")

    def reset(self):
        """Clear the namespace (start fresh).

        TODO: Implement this method.
        """
        # ╔══════════════════════════════════════════════════╗
        # ║  YOUR CODE HERE — replace the line below        ║
        # ╚══════════════════════════════════════════════════╝
        raise NotImplementedError("Implement reset()")


# ── Test your implementation ───────────────────────────────────────────────

print("=" * 60)
print("STATEFUL CODE INTERPRETER")
print("=" * 60)

try:
    interp = StatefulInterpreter()

    # Step 1: define variables
    print("\nStep 1: Define variables")
    result = interp.run("x = 10\ny = 20\nprint(f'x={x}, y={y}')")
    print(f"  stdout: {result['stdout'].strip()}")
    print(f"  success: {result['success']}")

    # Step 2: use variables from step 1
    print("\nStep 2: Use variables from step 1")
    result = interp.run("z = x + y\nprint(f'z = x + y = {z}')")
    print(f"  stdout: {result['stdout'].strip()}")
    print(f"  success: {result['success']}")

    # Step 3: more complex operations
    print("\nStep 3: Build on previous state")
    result = interp.run("""
import numpy as np
data = np.array([x, y, z])
print(f'data = {data}')
print(f'mean = {data.mean()}')
print(f'std = {data.std():.2f}')
""")
    print(f"  stdout: {result['stdout'].strip()}")

    # Step 4: error handling — state should survive
    print("\nStep 4: Error (state should survive)")
    result = interp.run("print(undefined_variable)")
    print(f"  stderr: {result['stderr'].strip()}")
    print(f"  success: {result['success']}")

    # Step 5: verify state survived the error
    print("\nStep 5: Verify state survived the error")
    result = interp.run("print(f'z is still {z}, data is still {data}')")
    print(f"  stdout: {result['stdout'].strip()}")

    # Step 6: check variables
    print("\nStep 6: List variables")
    variables = interp.get_variables()
    for name, value in variables.items():
        print(f"  {name} = {value}")

    # Step 7: reset
    print("\nStep 7: Reset")
    interp.reset()
    result = interp.run("print(x)")
    print(f"  After reset, trying to print x:")
    print(f"  stderr: {result['stderr'].strip()}")
    print(f"  success: {result['success']}")

except NotImplementedError:
    print("  ❌ Not implemented yet!")

print("\n" + "=" * 60)
print("REFLECTION QUESTIONS:")
print("  1. How is this different from using subprocess (Script 02)?")
print("     What are the tradeoffs?")
print("  2. What happens if the user runs 'import os; os.system(\"rm -rf /\")'?")
print("     How would you prevent this in production?")
print("  3. How would you add this as a tool for an LLM agent?")
print("     What system prompt would you use?")
print("  4. How would you limit memory usage if the user creates huge arrays?")
print("=" * 60)
