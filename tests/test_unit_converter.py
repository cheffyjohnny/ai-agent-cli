from __future__ import annotations

import pytest

from ai_agent.tools.unit_converter import UnitConversionError, convert_unit


def test_length_km_to_m():
    assert convert_unit(1, "km", "m") == 1000.0


def test_length_mi_to_km():
    assert convert_unit(1, "mi", "km") == pytest.approx(1.609344)


def test_weight_kg_to_lb():
    assert convert_unit(1, "kg", "lb") == pytest.approx(2.2046226, rel=1e-5)


def test_temperature_c_to_f():
    assert convert_unit(0, "c", "f") == 32
    assert convert_unit(100, "c", "f") == 212


def test_temperature_c_to_k():
    assert convert_unit(0, "c", "k") == pytest.approx(273.15)


def test_units_case_insensitive():
    assert convert_unit(1, "KM", "M") == 1000.0


def test_mismatched_unit_categories_raises():
    with pytest.raises(UnitConversionError):
        convert_unit(1, "kg", "km")


def test_unknown_unit_raises():
    with pytest.raises(UnitConversionError):
        convert_unit(1, "banana", "kg")
