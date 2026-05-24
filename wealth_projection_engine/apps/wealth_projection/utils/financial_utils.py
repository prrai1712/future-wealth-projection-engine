"""Financial calculation utilities."""

from __future__ import annotations

import math

from apps.wealth_projection.utils.math_utils import round_currency


def monthly_rate_from_annual(annual_rate: float) -> float:
    """Convert annual nominal rate to monthly compounding rate."""
    return (1.0 + annual_rate) ** (1.0 / 12.0) - 1.0


def future_value_monthly_contributions(
    monthly_contribution: float,
    annual_return: float,
    months: int,
) -> float:
    """
    Future value of a series of monthly contributions with monthly compounding.

    FV = PMT * [((1 + r)^n - 1) / r]
    """
    if months <= 0:
        return 0.0
    if monthly_contribution <= 0:
        return 0.0

    monthly_rate = monthly_rate_from_annual(annual_return)
    if abs(monthly_rate) < 1e-12:
        return round_currency(monthly_contribution * months)

    factor = (1.0 + monthly_rate) ** months
    fv = monthly_contribution * (factor - 1.0) / monthly_rate
    return round_currency(fv)


def compound_growth(initial: float, annual_return: float, months: int) -> float:
    """Compound an initial lump sum for a number of months."""
    if months <= 0 or initial <= 0:
        return round_currency(initial)
    monthly_rate = monthly_rate_from_annual(annual_return)
    return round_currency(initial * (1.0 + monthly_rate) ** months)


def payoff_months(principal: float, monthly_payment: float) -> int:
    """Calculate months to fully repay principal at fixed monthly payment."""
    if principal <= 0:
        return 0
    if monthly_payment <= 0:
        return math.inf  # type: ignore[return-value]
    return int(math.ceil(principal / monthly_payment))


def remaining_balance_after_months(
    principal: float,
    monthly_payment: float,
    months: int,
) -> float:
    """Remaining loan balance after N months of fixed payments."""
    if principal <= 0:
        return 0.0
    if monthly_payment <= 0:
        return round_currency(principal)
    paid = monthly_payment * months
    remaining = max(0.0, principal - paid)
    return round_currency(remaining)


def format_indian_currency(amount: float) -> str:
    """Format amount in Indian numbering style for explanations."""
    value = round(amount)
    if value < 0:
        return f"-₹{format_indian_currency(-value)[1:]}"

    s = str(value)
    if len(s) <= 3:
        return f"₹{s}"

    last_three = s[-3:]
    rest = s[:-3]
    parts: list[str] = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return f"₹{','.join(parts + [last_three])}"
