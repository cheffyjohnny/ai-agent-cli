from __future__ import annotations

import pytest

from ai_agent.tools.calculator import CalculatorError, calculate


def test_basic_arithmetic():
    assert calculate("2 + 3") == 5


def test_operator_precedence_and_parens():
    assert calculate("2 + 3 * 4") == 14
    assert calculate("(2 + 3) * 4") == 20


def test_division():
    assert calculate("10 / 4") == 2.5


def test_negative_numbers():
    assert calculate("-5 + 10") == 5


def test_division_by_zero_raises():
    with pytest.raises(CalculatorError):
        calculate("1 / 0")


def test_invalid_syntax_raises():
    with pytest.raises(CalculatorError):
        calculate("2 + ")


def test_disallows_non_arithmetic_code():
    with pytest.raises(CalculatorError):
        calculate("__import__('os').system('echo hi')")


def test_disallows_name_lookup():
    with pytest.raises(CalculatorError):
        calculate("some_variable + 1")
