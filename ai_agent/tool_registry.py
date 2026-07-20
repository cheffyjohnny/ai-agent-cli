from __future__ import annotations

from .tools.calculator import CalculatorError, calculate
from .tools.datetime_tool import get_current_datetime
from .tools.knowledge_base import KnowledgeBase
from .tools.unit_converter import UnitConversionError, convert_unit

# Gemini functionDeclarations — the schema the model sees when deciding
# whether and how to call a tool. Kept next to the registry so the schema
# and the dispatch logic can never drift apart from each other.
TOOL_DECLARATIONS = [
    {
        "name": "calculate",
        "description": "Evaluate a numeric arithmetic expression, e.g. '12 * (3 + 4)'.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The arithmetic expression to evaluate.",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "convert_unit",
        "description": (
            "Convert a numeric value between units of length (m, km, cm, mm, mi, ft, in), "
            "weight (kg, g, lb, oz), or temperature (c, f, k)."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "value": {"type": "number", "description": "The numeric value to convert."},
                "from_unit": {"type": "string", "description": "The unit to convert from."},
                "to_unit": {"type": "string", "description": "The unit to convert to."},
            },
            "required": ["value", "from_unit", "to_unit"],
        },
    },
    {
        "name": "get_current_datetime",
        "description": "Get the current date and time (UTC, ISO 8601). Use this for any question involving 'today', 'now', or the current date.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "lookup_country",
        "description": "Look up a country's capital city and population from a reference database.",
        "parameters": {
            "type": "object",
            "properties": {
                "country": {"type": "string", "description": "The country name, e.g. 'France'."}
            },
            "required": ["country"],
        },
    },
]


class ToolExecutionError(RuntimeError):
    pass


class ToolRegistry:
    def __init__(self):
        self._knowledge_base = KnowledgeBase()

    def declarations(self) -> list[dict]:
        return TOOL_DECLARATIONS

    def call(self, name: str, args: dict) -> dict:
        """Dispatch a tool call by name. Never raises for tool-level failures
        (bad expression, unknown country, etc.) — those come back as an
        {"error": ...} dict so the agent loop can feed the failure back to
        the model instead of crashing the whole conversation. Only raises
        ToolExecutionError for a genuinely unknown tool name, which signals
        a bug rather than a normal runtime failure."""
        try:
            if name == "calculate":
                return {"result": calculate(args["expression"])}
            if name == "convert_unit":
                result = convert_unit(args["value"], args["from_unit"], args["to_unit"])
                return {"result": result}
            if name == "get_current_datetime":
                return {"result": get_current_datetime()}
            if name == "lookup_country":
                country = self._knowledge_base.lookup_country(args["country"])
                if country is None:
                    return {"error": f"No data found for country '{args['country']}'."}
                return country
        except (CalculatorError, UnitConversionError, KeyError) as exc:
            return {"error": str(exc)}

        raise ToolExecutionError(f"Unknown tool: '{name}'")

    def close(self) -> None:
        self._knowledge_base.close()
