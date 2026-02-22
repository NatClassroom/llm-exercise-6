"""
MCP Math Server — a simple calculator exposed via MCP.

Tools: add, subtract, multiply, divide, power, sqrt

Run standalone:  uv run python servers/math_server.py
(Usually launched as a subprocess by the walkthrough scripts.)
"""

import math

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Math Server")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers together.

    Args:
        a: First number.
        b: Second number.
    """
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a.

    Args:
        a: First number.
        b: Number to subtract.
    """
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers.

    Args:
        a: First number.
        b: Second number.
    """
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide a by b.

    Args:
        a: Numerator.
        b: Denominator (must not be zero).
    """
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


@mcp.tool()
def power(base: float, exponent: float) -> float:
    """Raise base to the given exponent.

    Args:
        base: The base number.
        exponent: The exponent.
    """
    return base ** exponent


@mcp.tool()
def sqrt(number: float) -> float:
    """Compute the square root of a number.

    Args:
        number: A non-negative number.
    """
    if number < 0:
        raise ValueError("Cannot compute square root of a negative number")
    return math.sqrt(number)


if __name__ == "__main__":
    mcp.run()
