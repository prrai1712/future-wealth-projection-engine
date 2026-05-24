"""
Projection engine, loan, emergency fund, and expense percentage configuration.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


# Rent interpolation: sqrt curve maps salary to rent range (humanized housing choice)
RENT_INTERPOLATION_EXPONENT: Final[float] = 0.5

# Loan repayment allocation as fraction of post-expense surplus
@dataclass(frozen=True)
class LoanTier:
    max_loan_amount: float
    repayment_allocation: float


LOAN_TIERS: Final[list[LoanTier]] = [
    LoanTier(max_loan_amount=100_000, repayment_allocation=0.10),
    LoanTier(max_loan_amount=500_000, repayment_allocation=0.15),
    LoanTier(max_loan_amount=1_000_000, repayment_allocation=0.20),
    LoanTier(max_loan_amount=float("inf"), repayment_allocation=0.25),
]

# Emergency fund: fraction of surplus directed until target reached
EMERGENCY_FUND_SURPLUS_ALLOCATION: Final[float] = 0.20
EMERGENCY_FUND_TARGET_MONTHS: Final[int] = 6

# Investment return profiles (annual nominal)
@dataclass(frozen=True)
class InvestmentProfile:
    name: str
    annual_return: float
    description: str


INVESTMENT_PROFILES: Final[dict[str, InvestmentProfile]] = {
    "conservative": InvestmentProfile(
        name="Conservative",
        annual_return=0.08,
        description="Low risk portfolio with steady growth",
    ),
    "balanced": InvestmentProfile(
        name="Balanced",
        annual_return=0.12,
        description="Moderate risk with diversified growth",
    ),
    "aggressive": InvestmentProfile(
        name="Aggressive",
        annual_return=0.15,
        description="Higher growth potential with elevated volatility",
    ),
}

DEFAULT_INVESTMENT_PROFILE: Final[str] = "balanced"

# Expense category percentages of monthly salary by band (rent is dynamic)
EXPENSE_PERCENTAGES_BY_BAND: Final[dict[str, dict[str, float]]] = {
    "A": {
        "food": 0.14,
        "utilities": 0.06,
        "transportation": 0.08,
        "entertainment": 0.03,
        "shopping": 0.03,
        "health": 0.03,
        "subscriptions": 0.01,
        "miscellaneous": 0.06,
    },
    "B": {
        "food": 0.12,
        "utilities": 0.05,
        "transportation": 0.08,
        "entertainment": 0.04,
        "shopping": 0.04,
        "health": 0.03,
        "subscriptions": 0.01,
        "miscellaneous": 0.05,
    },
    "C": {
        "food": 0.10,
        "utilities": 0.05,
        "transportation": 0.07,
        "entertainment": 0.05,
        "shopping": 0.04,
        "health": 0.03,
        "subscriptions": 0.01,
        "miscellaneous": 0.05,
    },
    "D": {
        "food": 0.08,
        "utilities": 0.04,
        "transportation": 0.06,
        "entertainment": 0.06,
        "shopping": 0.05,
        "health": 0.03,
        "subscriptions": 0.01,
        "miscellaneous": 0.04,
    },
    "E": {
        "food": 0.07,
        "utilities": 0.04,
        "transportation": 0.05,
        "entertainment": 0.07,
        "shopping": 0.06,
        "health": 0.03,
        "subscriptions": 0.02,
        "miscellaneous": 0.04,
    },
}

ESSENTIAL_EXPENSE_CATEGORIES: Final[tuple[str, ...]] = (
    "rent",
    "food",
    "utilities",
    "transportation",
)

PROJECTION_HORIZONS_MONTHS: Final[tuple[int, ...]] = (6, 12, 24)
