"""Emergency fund planning engine."""

from __future__ import annotations

import math
from dataclasses import dataclass

from apps.wealth_projection.constants.projection_config import (
    EMERGENCY_FUND_SURPLUS_ALLOCATION,
    EMERGENCY_FUND_TARGET_MONTHS,
)
from apps.wealth_projection.utils.math_utils import round_currency


@dataclass(frozen=True)
class EmergencyFundResult:
    """Emergency fund target and contribution plan."""

    target_fund: float
    monthly_contribution: float
    fund_completion_months: int | float
    current_coverage_months: float
    essential_monthly_expenses: float

    def to_dict(self) -> dict[str, float | int]:
        return {
            "target_fund": self.target_fund,
            "monthly_contribution": self.monthly_contribution,
            "fund_completion_months": self.fund_completion_months,
            "current_coverage_months": self.current_coverage_months,
            "essential_monthly_expenses": self.essential_monthly_expenses,
        }


class EmergencyFundCalculator:
    """
    Plans emergency fund to cover 6 months of essential expenses.

    Contribution is drawn from monthly surplus after expenses and debt.
    """

    def calculate(
        self,
        essential_monthly_expenses: float,
        salary: float,
        total_monthly_expenses: float,
        monthly_loan_payment: float,
        existing_fund: float = 0.0,
    ) -> EmergencyFundResult:
        target = round_currency(essential_monthly_expenses * EMERGENCY_FUND_TARGET_MONTHS)
        surplus = max(0.0, salary - total_monthly_expenses - monthly_loan_payment)

        gap = max(0.0, target - existing_fund)
        contribution = round_currency(surplus * EMERGENCY_FUND_SURPLUS_ALLOCATION)

        if gap <= 0:
            completion_months: int | float = 0
        elif contribution <= 0:
            completion_months = float("inf")
        else:
            completion_months = int(math.ceil(gap / contribution))

        if essential_monthly_expenses > 0:
            coverage = round_currency(existing_fund / essential_monthly_expenses)
        else:
            coverage = 0.0

        return EmergencyFundResult(
            target_fund=target,
            monthly_contribution=contribution,
            fund_completion_months=completion_months,
            current_coverage_months=coverage,
            essential_monthly_expenses=round_currency(essential_monthly_expenses),
        )
