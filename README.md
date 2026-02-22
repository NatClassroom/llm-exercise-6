# Exercise 6 — Code Execution & MCP Lab

Learn how LLMs can **write and run code** and how to connect them to external tools via the **Model Context Protocol (MCP)**.

## Setup

```bash
cp .env.sample .env          # add your GEMINI_API_KEY
uv sync                      # install dependencies
```

## Part 1: Code Execution (Scripts 01–03)

| Script | Topic |
|--------|-------|
| `01_code_execution_builtin.py` | Gemini's built-in `code_execution` tool |
| `02_custom_code_executor.py` | Build a subprocess-based code executor |
| `03_data_analysis_agent.py` | Agent writes pandas code to analyze CSV data |

```bash
uv run python 01_code_execution_builtin.py
uv run python 02_custom_code_executor.py
uv run python 03_data_analysis_agent.py
```

## Part 2: MCP (Scripts 04–06)

| Script | Topic |
|--------|-------|
| `04_mcp_server_basics.py` | Build & connect to your first MCP server |
| `05_mcp_resources.py` | MCP resources and prompt templates |
| `06_mcp_llm_agent.py` | Wire MCP tools into a Gemini agent loop |

```bash
uv run python 04_mcp_server_basics.py
uv run python 05_mcp_resources.py
uv run python 06_mcp_llm_agent.py
```

## Exercises

| Exercise | Topic |
|----------|-------|
| `ex1_self_debugging.py` | Code exec: auto-fix errors and retry |
| `ex2_visualization.py` | Code exec: generate matplotlib charts |
| `ex3_stateful_interpreter.py` | Code exec: persistent state across runs |
| `ex4_tool_server.py` | MCP: build a unit converter server |
| `ex5_data_server.py` | MCP: build a data query server |
| `ex6_multi_server_agent.py` | MCP: agent uses 2+ servers |
| `ex7_code_and_mcp.py` | Combined: code exec + MCP tools |
| `ex8_bonus_pipeline.py` | Bonus: full data analysis pipeline |

```bash
uv run python exercises/ex1_self_debugging.py
# ... etc
```
