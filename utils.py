"""
Shared utilities for Exercise 6 — Code Execution & MCP Lab.

Provides:
  - get_client()   — Gemini client from GEMINI_API_KEY env var
  - generate()     — wrapper with retry on 429 / 503
  - execute_code() — sandboxed subprocess code executor
  - GENERATION_MODEL constant
"""

import os
import subprocess
import sys
import tempfile
import textwrap
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

GENERATION_MODEL = "gemini-2.5-flash-lite"


def get_client() -> genai.Client:
    """Return a Gemini client using the GEMINI_API_KEY env var."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: Set GEMINI_API_KEY in your .env file.")
        sys.exit(1)
    return genai.Client(api_key=api_key)


def generate(
    client: genai.Client,
    *,
    model: str = GENERATION_MODEL,
    contents,
    config: types.GenerateContentConfig | None = None,
    max_retries: int = 5,
):
    """Call client.models.generate_content with automatic retry on 429/503."""
    for attempt in range(max_retries):
        try:
            return client.models.generate_content(
                model=model, contents=contents, config=config,
            )
        except Exception as e:
            error_str = str(e)
            if ("429" in error_str or "503" in error_str) and attempt < max_retries - 1:
                wait = 2 ** attempt
                print(f"  ⏳ Rate limited, retrying in {wait}s...")
                time.sleep(wait)
            else:
                raise


def execute_code(code: str, timeout: int = 10) -> dict:
    """Execute Python code in a subprocess and return stdout/stderr.

    Args:
        code: Python source code to execute.
        timeout: Maximum execution time in seconds.

    Returns:
        Dict with keys: "stdout", "stderr", "success" (bool).
    """
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False
    ) as f:
        f.write(code)
        f.flush()
        tmp_path = f.name

    try:
        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=os.path.dirname(tmp_path),
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": f"TimeoutError: Code execution exceeded {timeout}s limit.",
            "success": False,
        }
    finally:
        os.unlink(tmp_path)
