"""Loan analysis and repayment planning engine."""

from __future__ import annotations

import math
from dataclasses import dataclass

from apps.wealth_projection.constants.projection_config import LOAN_TIERS
from apps.wealth_projection.utils.financial_utils import (
    payoff_months,
    remaining_balance_after_months,
)
from apps.wealth_projection.utils.math_utils import round_currency


@dataclass(frozen=True)
class LoanAnalysisResult:
    """Comprehensive loan repayment analysis."""

    outstanding_loan: float
    repayment_allocation_rate: float
    monthly_payment: float
    payoff_months: int | float
    remaining_loan_after_6_months: float
    remaining_loan_after_12_months: float
    remaining_loan_after_24_months: float

    def to_dict(self) -> dict[str, float | int]:
        return {
            "outstanding_loan": self.outstanding_loan,
            "repayment_allocation_rate": self.repayment_allocation_rate,
            "monthly_payment": self.monthly_payment,
            "payoff_months": self.payoff_months,
            "remaining_loan_after_6_months": self.remaining_loan_after_6_months,
            "remaining_loan_after_12_months": self.remaining_loan_after_12_months,
            "remaining_loan_after_24_months": self.remaining_loan_after_24_months,
        }


class LoanCalculator:
    """
    Computes loan repayment from surplus income.

    Repayment allocation is a tiered percentage of monthly surplus
    (salary minus total expenses).
    """

    def calculate(
        self,
        loan_amount: float,
        salary: float,
        total_monthly_expenses: float,
    ) -> LoanAnalysisResult:
        if loan_amount <= 0:
            return LoanAnalysisResult(
                outstanding_loan=0.0,
                repayment_allocation_rate=0.0,
                monthly_payment=0.0,
                payoff_months=0,
                remaining_loan_after_6_months=0.0,
                remaining_loan_after_12_months=0.0,
                remaining_loan_after_24_months=0.0,
            )

        surplus = max(0.0, salary - total_monthly_expenses)
        allocation_rate = self._allocation_rate(loan_amount)
        monthly_payment = round_currency(surplus * allocation_rate)

        # Ensure meaningful progress: at least pay off within 60 months if surplus exists
        if monthly_payment > 0:
            min_payment = loan_amount / 60.0
            monthly_payment = round_currency(max(monthly_payment, min_payment))
            monthly_payment = min(monthly_payment, loan_amount)

        months_to_payoff = payoff_months(loan_amount, monthly_payment)
        if months_to_payoff == math.inf:
            months_to_payoff = float("inf")

        return LoanAnalysisResult(
            outstanding_loan=round_currency(loan_amount),
            repayment_allocation_rate=allocation_rate,
            monthly_payment=monthly_payment,
            payoff_months=months_to_payoff,
            remaining_loan_after_6_months=remaining_balance_after_months(
                loan_amount, monthly_payment, 6
            ),
            remaining_loan_after_12_months=remaining_balance_after_months(
                loan_amount, monthly_payment, 12
            ),
            remaining_loan_after_24_months=remaining_balance_after_months(
                loan_amount, monthly_payment, 24
            ),
        )

    def _allocation_rate(self, loan_amount: float) -> float:
        for tier in LOAN_TIERS:
            if loan_amount <= tier.max_loan_amount:
                return tier.repayment_allocation
        return LOAN_TIERS[-1].repayment_allocation
