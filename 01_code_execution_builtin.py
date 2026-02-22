"""
Script 01 — Gemini Built-in Code Execution
============================================
Gemini can generate AND execute Python code natively using its built-in
code_execution tool.  This turns the LLM into a calculator / computer —
it can write code, run it, read the output, and incorporate results into
its answer.

Run:  uv run python 01_code_execution_builtin.py
"""

from google.genai import types

from utils import GENERATION_MODEL, generate, get_client

client = get_client()

CODE_EXECUTION_TOOL = types.Tool(code_execution=types.ToolCodeExecution())

# ── 1. Simple math problem ────────────────────────────────────────────────
# Without code execution the model might do arithmetic in its head (and
# sometimes get it wrong).  With code execution it writes a small program,
# runs it, and reports the exact answer.

print("=" * 60)
print("1. SIMPLE MATH — with code execution")
print("=" * 60)

response = generate(
    client,
    contents="What is the sum of the first 50 prime numbers?",
    config=types.GenerateContentConfig(
        tools=[CODE_EXECUTION_TOOL],
    ),
)

print(f"\nFull response text:\n{response.text}\n")

# ── 2. Inspect response parts ────────────────────────────────────────────
# Gemini returns structured parts: executable_code, code_execution_result,
# and text.  Let's look at each one.

print("=" * 60)
print("2. INSPECTING RESPONSE PARTS")
print("=" * 60)

for i, part in enumerate(response.candidates[0].content.parts):
    if part.executable_code:
        print(f"\nPart {i} — executable_code:")
        print(f"  Language: {part.executable_code.language}")
        print(f"  Code:\n    " + part.executable_code.code.replace("\n", "\n    "))
    elif part.code_execution_result:
        print(f"\nPart {i} — code_execution_result:")
        print(f"  Outcome: {part.code_execution_result.outcome}")
        print(f"  Output:  {part.code_execution_result.output}")
    elif part.text:
        print(f"\nPart {i} — text:")
        print(f"  {part.text[:200]}")

# ── 3. String manipulation ───────────────────────────────────────────────
# Not just math — the model can write code for any text processing task.

print("\n" + "=" * 60)
print("3. STRING MANIPULATION")
print("=" * 60)

response = generate(
    client,
    contents=(
        "Take the sentence 'the quick brown fox jumps over the lazy dog' "
        "and tell me: how many unique letters does it use?  Is it a pangram? "
        "What is the most common letter?"
    ),
    config=types.GenerateContentConfig(
        tools=[CODE_EXECUTION_TOOL],
    ),
)
print(f"\n{response.text}")

# ── 4. Compare: WITH vs WITHOUT code execution ──────────────────────────
# The same question answered two ways — notice how code execution gives
# a precise answer while the plain model may approximate or hallucinate.

print("=" * 60)
print("4. COMPARISON — with vs without code execution")
print("=" * 60)

question = "What is 7! + 13! - 999999?  Give the exact number."

print(f"\nQuestion: {question}\n")

response_with = generate(
    client,
    contents=question,
    config=types.GenerateContentConfig(
        tools=[CODE_EXECUTION_TOOL],
    ),
)
print(f"WITH code execution:\n  {response_with.text.strip()}\n")

response_without = generate(
    client,
    contents=question,
)
print(f"WITHOUT code execution:\n  {response_without.text.strip()}\n")

# ── 5. Limitations ──────────────────────────────────────────────────────
# Built-in code execution runs in a sandbox — no file I/O, no pip
# installs, limited library access.

print("=" * 60)
print("5. LIMITATIONS of built-in code execution")
print("=" * 60)

response = generate(
    client,
    contents=(
        "Write Python code that reads a CSV file called 'data.csv' "
        "and computes the average of the 'price' column using pandas."
    ),
    config=types.GenerateContentConfig(
        tools=[CODE_EXECUTION_TOOL],
    ),
)

print(f"\n{response.text}")
print()

# The model will likely explain that it can't do file I/O or import pandas
# in the sandbox.  This motivates Script 02: building our own executor.

for part in response.candidates[0].content.parts:
    if part.code_execution_result and part.code_execution_result.outcome != 1:
        print("(As expected, the sandbox doesn't support file I/O / pandas.)")
        print("This is why we'll build a CUSTOM code executor in Script 02!")
        break

print("\n" + "=" * 60)
print("KEY TAKEAWAY")
print("  Code execution gives LLMs a calculator / computer.")
print("  Built-in execution is convenient but limited.")
print("  For full library access, we need a custom executor (next script).")
print("=" * 60)
