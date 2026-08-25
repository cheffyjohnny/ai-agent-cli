# ai-agent-cli

A CLI AI agent that answers questions by actually **calling real tools** — a calculator, a unit converter, the current date/time, and a country-facts database — instead of only generating text. Ask something that needs a tool, and the model decides to call it, gets the real result, and reasons from that.

| Area | Technology |
|---|---|
| Language | Python 3.9+ |
| Model | Gemini API (function calling / tool use) |
| Model fallback chain | `gemini-3.5-flash` → `gemini-2.5-flash` → `gemini-2.5-flash-lite`, with retry on 503 |
| Tools | Calculator (safe AST-based eval), unit converter, current datetime, SQLite-backed country facts |

## How it works

This is the "agent" pattern: not one API call, but a loop.

1. **Ask** — your question is sent to Gemini along with a list of available tools (name, description, parameter schema).
2. **Decide** — the model can either answer directly, or respond with a *function call* request (e.g. `calculate(expression="68170000/1000")`) instead of text.
3. **Execute** — the app (not the model) actually runs that function locally and gets a real result.
4. **Feed back** — the result is sent back to the model as a new turn in the conversation.
5. **Repeat** — the model can call another tool based on that result (e.g. look up a country, then do arithmetic on its population), or give a final text answer. The loop is capped at a maximum number of iterations so it can never run forever.

Example of a real chained call: *"What is the capital of France, and what is its population divided by 1000?"* → the model calls `lookup_country("France")`, gets `{capital: "Paris", population: 68170000}`, then calls `calculate("68170000/1000")`, gets `68170`, then answers in plain English citing both real results — no hallucinated numbers.

None of the tools require an external API key beyond Gemini itself — the country database is a small reference dataset seeded into a real in-memory SQLite DB, not a live API.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
cp .env.example .env   # then fill in GEMINI_API_KEY
```

## Commands

| Command | Purpose |
|---|---|
| `.venv/bin/ai-agent` | Run the interactive CLI |
| `.venv/bin/pytest` | Run the test suite |

## MCP server (optional)

The same four tools are also exposed as an [MCP](https://modelcontextprotocol.io)
server (`ai_agent/mcp_server.py`), so any MCP client (Claude Desktop, Claude
Code, etc.) can call them too — not just Gemini via the agent loop above. It
reuses `ToolRegistry.call()` directly rather than duplicating any tool logic.

This needs its **own, separate virtual environment** — the `mcp` SDK requires
Python ≥3.10, while the rest of this project only requires 3.9+:

```bash
python3.12 -m venv .venv-mcp
.venv-mcp/bin/pip install -r requirements-mcp.txt
.venv-mcp/bin/python -m ai_agent.mcp_server    # stdio MCP server
.venv-mcp/bin/mcp dev ai_agent/mcp_server.py    # interactive inspector UI
```

## Architecture

```
ai_agent/
  tools/
    calculator.py        # AST-based safe arithmetic evaluator (no eval())
    unit_converter.py     # length / weight / temperature conversion
    datetime_tool.py      # current UTC date/time (injectable clock for tests)
    knowledge_base.py     # SQLite-backed country facts lookup
  tool_registry.py         # tool schemas (functionDeclarations) + dispatch
  agent_client.py           # AgentClient ABC + GeminiAgentClient (Gemini REST function calling)
  agent.py                   # Agent — the call/execute/feed-back loop
  cli.py                      # interactive entrypoint
```

Same fake-based testing philosophy as the sibling portfolio projects [rag-doc-chat](../rag-doc-chat) and [word-chain-game-with-ai-cli](../word-chain-game-with-ai-cli): a `ScriptedAgentClient` fake scripts exact multi-step tool-calling conversations in tests, with zero real network calls, while the real `GeminiAgentClient` is only exercised in a manual smoke test.

Built with the assistance of Claude Code.
