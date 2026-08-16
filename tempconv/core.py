"""Core temperature parsing and conversion helpers."""

from __future__ import annotations

import math
import re
from typing import Iterable

ABSOLUTE_ZERO_C = -273.15
_SCALE_ALIASES = {
    "C": "C",
    "CELSIUS": "C",
    "F": "F",
    "FAHRENHEIT": "F",
    "K": "K",
    "KELVIN": "K",
}
_TEMP_RE = re.compile(r"^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*([CFKcfk])\s*$")


class TemperatureError(ValueError):
    """Raised when input is malformed or below absolute zero."""


def parse_scale(text: str) -> str:
    """Return a canonical scale letter for a user supplied scale."""
    key = text.strip().upper()
    try:
        return _SCALE_ALIASES[key]
    except KeyError as exc:
        raise TemperatureError(f"unknown scale: {text!r}") from exc


def parse_temperature(text: str) -> tuple[float, str]:
    """Parse strings such as 21C or -4.5 f."""
    match = _TEMP_RE.match(text)
    if match is None:
        raise TemperatureError(f"bad temperature: {text!r}")
    value = float(match.group(1))
    if not math.isfinite(value):
        raise TemperatureError("temperature must be finite")
    return value, match.group(2).upper()


def to_celsius(value: float, scale: str) -> float:
    """Convert a value in scale to Celsius."""
    scale = parse_scale(scale)
    if scale == "C":
        celsius = value
    elif scale == "F":
        celsius = (value - 32.0) * 5.0 / 9.0
    else:
        celsius = value - 273.15
    if celsius < ABSOLUTE_ZERO_C - 1e-9:
        raise TemperatureError("temperature is below absolute zero")
    return celsius


def from_celsius(celsius: float, scale: str) -> float:
    """Convert Celsius to scale."""
    scale = parse_scale(scale)
    if scale == "C":
        return celsius
    if scale == "F":
        return celsius * 9.0 / 5.0 + 32.0
    return celsius + 273.15


def convert(value: float, from_scale: str, to_scale: str) -> float:
    """Convert a value between any two supported scales."""
    return from_celsius(to_celsius(value, from_scale), to_scale)


def format_temperature(value: float, scale: str, precision: int = 1) -> str:
    """Format a value with the scale suffix and fixed precision."""
    if precision < 0 or precision > 6:
        raise TemperatureError("precision must be between 0 and 6")
    return f"{value:.{precision}f}{parse_scale(scale)}"


def convert_lines(lines: Iterable[str], to_scale: str, precision: int = 1) -> list[str]:
    """Convert one temperature per line, skipping blanks and comments."""
    results: list[str] = []
    target = parse_scale(to_scale)
    for number, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            value, scale = parse_temperature(line)
            converted = convert(value, scale, target)
            results.append(format_temperature(converted, target, precision))
        except TemperatureError as exc:
            raise TemperatureError(f"line {number}: {exc}") from exc
    return results
