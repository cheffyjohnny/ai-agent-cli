from __future__ import annotations

from mcp.server import MCPServer

from .tool_registry import ToolRegistry

# Exposes the same four tools ai-agent-cli's own Gemini-facing agent loop
# uses (agent.py) as an MCP server instead — so any MCP client (Claude
# Desktop, Claude Code, the `mcp dev` inspector, etc.) can call them too.
#
# Deliberately reuses ToolRegistry.call() rather than re-implementing each
# tool's dispatch/error-handling here — same reasoning as the rest of this
# project's "reuse, don't duplicate" pattern. The MCP layer only adds the
# schema/registration glue; the actual tool logic and its tested error
# handling (bad expression, unknown country, etc. -> {"error": ...}) stays
# exactly as it is in tool_registry.py.

mcp = MCPServer(
    name="ai-agent-cli-tools",
    version="1.0.0",
    instructions=(
        "Calculator, unit converter, current-datetime, and country-lookup "
        "tools reused from ai-agent-cli's own agent (see agent.py / "
        "tool_registry.py in the same project)."
    ),
)

_registry = ToolRegistry()


# NOTE: these wrappers are `async def` (with no actual `await` inside) on
# purpose, not just to match convention. The MCP SDK runs *sync* tool
# functions in a worker thread pool, but `_registry`'s KnowledgeBase holds a
# `sqlite3` connection created in the main thread, and sqlite3 connections
# are thread-bound by default — a sync def here throws
# "SQLite objects created in a thread can only be used in that same thread."
# Declaring these async keeps them on the event loop's own thread instead,
# sidestepping the issue without touching the original, already-tested
# knowledge_base.py connection setup.


@mcp.tool()
async def calculate(expression: str) -> dict:
    """Evaluate a numeric arithmetic expression, e.g. '12 * (3 + 4)'."""
    return _registry.call("calculate", {"expression": expression})


@mcp.tool()
async def convert_unit(value: float, from_unit: str, to_unit: str) -> dict:
    """Convert a numeric value between units of length (m, km, cm, mm, mi, ft, in),
    weight (kg, g, lb, oz), or temperature (c, f, k)."""
    return _registry.call(
        "convert_unit", {"value": value, "from_unit": from_unit, "to_unit": to_unit}
    )


@mcp.tool()
async def get_current_datetime() -> dict:
    """Get the current date and time (UTC, ISO 8601)."""
    return _registry.call("get_current_datetime", {})


@mcp.tool()
async def lookup_country(country: str) -> dict:
    """Look up a country's capital city and population from a reference database."""
    return _registry.call("lookup_country", {"country": country})


def main() -> None:
    mcp.run()  # stdio transport by default — what Claude Desktop/Code expect


if __name__ == "__main__":
    main()
