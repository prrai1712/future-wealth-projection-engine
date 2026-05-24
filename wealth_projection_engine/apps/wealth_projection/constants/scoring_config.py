"""
Wealth score weightage and grade thresholds.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class ScoreWeights:
    savings_capacity: float
    investment_capacity: float
    debt_burden: float
    emergency_preparedness: float


SCORE_WEIGHTS: Final[ScoreWeights] = ScoreWeights(
    savings_capacity=30.0,
    investment_capacity=30.0,
    debt_burden=20.0,
    emergency_preparedness=20.0,
)

# Component score normalization thresholds
SAVINGS_RATE_EXCELLENT: Final[float] = 0.35
SAVINGS_RATE_GOOD: Final[float] = 0.20
SAVINGS_RATE_FAIR: Final[float] = 0.10

INVESTMENT_RATIO_EXCELLENT: Final[float] = 0.25
INVESTMENT_RATIO_GOOD: Final[float] = 0.15
INVESTMENT_RATIO_FAIR: Final[float] = 0.08

DEBT_TO_ANNUAL_INCOME_LOW: Final[float] = 0.5
DEBT_TO_ANNUAL_INCOME_MODERATE: Final[float] = 1.5
DEBT_TO_ANNUAL_INCOME_HIGH: Final[float] = 3.0

EMERGENCY_MONTHS_TARGET: Final[float] = 6.0

GRADE_THRESHOLDS: Final[list[tuple[float, str]]] = [
    (90.0, "A+"),
    (80.0, "A"),
    (70.0, "B+"),
    (60.0, "B"),
    (50.0, "C"),
    (0.0, "D"),
]
