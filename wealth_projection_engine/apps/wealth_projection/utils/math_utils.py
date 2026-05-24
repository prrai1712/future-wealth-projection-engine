"""Mathematical utilities for financial calculations."""

from __future__ import annotations


def clamp(value: float, minimum: float, maximum: float) -> float:
    """Clamp value between minimum and maximum inclusive."""
    return max(minimum, min(maximum, value))


def interpolate(value: float, start: float, end: float, out_min: float, out_max: float) -> float:
    """
    Linear interpolation: map value from [start, end] to [out_min, out_max].

    Value is clamped to the input range before interpolation.
    """
    if end <= start:
        return out_min
    ratio = clamp((value - start) / (end - start), 0.0, 1.0)
    return out_min + ratio * (out_max - out_min)


def power_interpolate(
    value: float,
    start: float,
    end: float,
    out_min: float,
    out_max: float,
    exponent: float = 0.5,
) -> float:
    """
    Non-linear interpolation using power curve on normalized position.

    exponent < 1 biases toward lower output (suitable for rent vs salary).
    """
    if end <= start:
        return out_min
    ratio = clamp((value - start) / (end - start), 0.0, 1.0)
    curved = ratio**exponent
    return out_min + curved * (out_max - out_min)


def round_currency(amount: float, decimals: int = 2) -> float:
    """Round to currency precision."""
    return round(amount, decimals)
