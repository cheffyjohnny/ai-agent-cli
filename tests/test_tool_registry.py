from __future__ import annotations

from ai_agent.tool_registry import ToolExecutionError, ToolRegistry
import pytest


def test_declarations_names_match_dispatch():
    registry = ToolRegistry()
    names = {decl["name"] for decl in registry.declarations()}
    assert names == {"calculate", "convert_unit", "get_current_datetime", "lookup_country"}
    registry.close()


def test_call_calculate():
    registry = ToolRegistry()
    assert registry.call("calculate", {"expression": "2 + 2"}) == {"result": 4}
    registry.close()


def test_call_calculate_bad_expression_returns_error_not_raise():
    registry = ToolRegistry()
    result = registry.call("calculate", {"expression": "1 / 0"})
    assert "error" in result
    registry.close()


def test_call_convert_unit():
    registry = ToolRegistry()
    result = registry.call("convert_unit", {"value": 1, "from_unit": "km", "to_unit": "m"})
    assert result == {"result": 1000.0}
    registry.close()


def test_call_get_current_datetime():
    registry = ToolRegistry()
    result = registry.call("get_current_datetime", {})
    assert "result" in result
    registry.close()


def test_call_lookup_country():
    registry = ToolRegistry()
    result = registry.call("lookup_country", {"country": "Japan"})
    assert result["capital"] == "Tokyo"
    registry.close()


def test_call_lookup_unknown_country_returns_error_not_raise():
    registry = ToolRegistry()
    result = registry.call("lookup_country", {"country": "Narnia"})
    assert "error" in result
    registry.close()


def test_call_unknown_tool_raises():
    registry = ToolRegistry()
    with pytest.raises(ToolExecutionError):
        registry.call("not_a_real_tool", {})
    registry.close()
