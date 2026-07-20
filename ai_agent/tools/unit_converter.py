from __future__ import annotations

# Base-unit factors: multiply the input by this to get the base unit
# (meters for length, kilograms for weight). Temperature isn't linear
# from a shared zero point, so it's handled separately.
_LENGTH_TO_METERS = {
    "m": 1.0,
    "km": 1000.0,
    "cm": 0.01,
    "mm": 0.001,
    "mi": 1609.344,
    "ft": 0.3048,
    "in": 0.0254,
}

_WEIGHT_TO_KG = {
    "kg": 1.0,
    "g": 0.001,
    "lb": 0.45359237,
    "oz": 0.028349523125,
}


class UnitConversionError(ValueError):
    pass


def convert_unit(value: float, from_unit: str, to_unit: str) -> float:
    from_unit = from_unit.strip().lower()
    to_unit = to_unit.strip().lower()

    if from_unit in ("c", "f", "k") or to_unit in ("c", "f", "k"):
        return _convert_temperature(value, from_unit, to_unit)

    if from_unit in _LENGTH_TO_METERS and to_unit in _LENGTH_TO_METERS:
        meters = value * _LENGTH_TO_METERS[from_unit]
        return meters / _LENGTH_TO_METERS[to_unit]

    if from_unit in _WEIGHT_TO_KG and to_unit in _WEIGHT_TO_KG:
        kg = value * _WEIGHT_TO_KG[from_unit]
        return kg / _WEIGHT_TO_KG[to_unit]

    raise UnitConversionError(
        f"Unsupported or mismatched units: '{from_unit}' -> '{to_unit}'"
    )


def _convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in ("c", "f", "k") or to_unit not in ("c", "f", "k"):
        raise UnitConversionError(
            f"Unsupported or mismatched units: '{from_unit}' -> '{to_unit}'"
        )

    if from_unit == "c":
        celsius = value
    elif from_unit == "f":
        celsius = (value - 32) * 5 / 9
    else:  # k
        celsius = value - 273.15

    if to_unit == "c":
        return celsius
    if to_unit == "f":
        return celsius * 9 / 5 + 32
    return celsius + 273.15
