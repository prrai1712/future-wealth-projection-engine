"""Wealth score and financial health grade engine."""

from __future__ import annotations

from dataclasses import dataclass

from apps.wealth_projection.constants.scoring_config import (
    DEBT_TO_ANNUAL_INCOME_HIGH,
    DEBT_TO_ANNUAL_INCOME_LOW,
    DEBT_TO_ANNUAL_INCOME_MODERATE,
    EMERGENCY_MONTHS_TARGET,
    GRADE_THRESHOLDS,
    INVESTMENT_RATIO_EXCELLENT,
    INVESTMENT_RATIO_FAIR,
    INVESTMENT_RATIO_GOOD,
    SAVINGS_RATE_EXCELLENT,
    SAVINGS_RATE_FAIR,
    SAVINGS_RATE_GOOD,
    SCORE_WEIGHTS,
)
from apps.wealth_projection.utils.math_utils import clamp, round_currency


@dataclass(frozen=True)
class WealthScoreResult:
    """Wealth score with grade and component breakdown."""

    score: float
    grade: str
    components: dict[str, float]

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "grade": self.grade,
            "components": self.components,
        }


class WealthScoreCalculator:
    """
    Computes holistic financial health score (0-100).

    Weightage:
    - Savings Capacity: 30
    - Investment Capacity: 30
    - Debt Burden: 20
    - Emergency Preparedness: 20
    """

    def calculate(
        self,
        salary: float,
        total_monthly_expenses: float,
        monthly_investment: float,
        loan_amount: float,
        emergency_contribution: float,
        essential_monthly_expenses: float,
        emergency_target: float,
    ) -> WealthScoreResult:
        savings_rate = self._savings_rate(salary, total_monthly_expenses)
        investment_ratio = monthly_investment / salary if salary > 0 else 0.0
        debt_ratio = loan_amount / (salary * 12) if salary > 0 else 0.0
        emergency_progress = self._emergency_progress(
            emergency_contribution, essential_monthly_expenses, emergency_target
        )

        savings_component = self._score_savings_rate(savings_rate) * SCORE_WEIGHTS.savings_capacity
        investment_component = (
            self._score_investment_ratio(investment_ratio) * SCORE_WEIGHTS.investment_capacity
        )
        debt_component = self._score_debt_burden(debt_ratio) * SCORE_WEIGHTS.debt_burden
        emergency_component = (
            self._score_emergency(emergency_progress) * SCORE_WEIGHTS.emergency_preparedness
        )

        total = savings_component + investment_component + debt_component + emergency_component
        score = round_currency(clamp(total, 0.0, 100.0), 0)
        grade = self._grade_from_score(score)

        return WealthScoreResult(
            score=score,
            grade=grade,
            components={
                "savings_capacity": round_currency(savings_component, 1),
                "investment_capacity": round_currency(investment_component, 1),
                "debt_burden": round_currency(debt_component, 1),
                "emergency_preparedness": round_currency(emergency_component, 1),
            },
        )

    def _savings_rate(self, salary: float, expenses: float) -> float:
        if salary <= 0:
            return 0.0
        return max(0.0, (salary - expenses) / salary)

    def _emergency_progress(
        self,
        contribution: float,
        essential: float,
        target: float,
    ) -> float:
        if target <= 0:
            return 1.0
        months_building = (contribution * EMERGENCY_MONTHS_TARGET) / target if target else 0
        implied_coverage = min(1.0, months_building / EMERGENCY_MONTHS_TARGET)
        if essential > 0 and contribution > 0:
            monthly_coverage = contribution / essential
            implied_coverage = max(implied_coverage, min(1.0, monthly_coverage / 2.0))
        return implied_coverage

    def _score_savings_rate(self, rate: float) -> float:
        if rate >= SAVINGS_RATE_EXCELLENT:
            return 1.0
        if rate >= SAVINGS_RATE_GOOD:
            return 0.75 + 0.25 * (rate - SAVINGS_RATE_GOOD) / (
                SAVINGS_RATE_EXCELLENT - SAVINGS_RATE_GOOD
            )
        if rate >= SAVINGS_RATE_FAIR:
            return 0.45 + 0.30 * (rate - SAVINGS_RATE_FAIR) / (
                SAVINGS_RATE_GOOD - SAVINGS_RATE_FAIR
            )
        return 0.45 * rate / SAVINGS_RATE_FAIR if SAVINGS_RATE_FAIR else 0.0

    def _score_investment_ratio(self, ratio: float) -> float:
        if ratio >= INVESTMENT_RATIO_EXCELLENT:
            return 1.0
        if ratio >= INVESTMENT_RATIO_GOOD:
            return 0.7 + 0.3 * (ratio - INVESTMENT_RATIO_GOOD) / (
                INVESTMENT_RATIO_EXCELLENT - INVESTMENT_RATIO_GOOD
            )
        if ratio >= INVESTMENT_RATIO_FAIR:
            return 0.4 + 0.3 * (ratio - INVESTMENT_RATIO_FAIR) / (
                INVESTMENT_RATIO_GOOD - INVESTMENT_RATIO_FAIR
            )
        return 0.4 * ratio / INVESTMENT_RATIO_FAIR if INVESTMENT_RATIO_FAIR else 0.0

    def _score_debt_burden(self, debt_to_annual_income: float) -> float:
        if debt_to_annual_income <= DEBT_TO_ANNUAL_INCOME_LOW:
            return 1.0
        if debt_to_annual_income <= DEBT_TO_ANNUAL_INCOME_MODERATE:
            span = DEBT_TO_ANNUAL_INCOME_MODERATE - DEBT_TO_ANNUAL_INCOME_LOW
            return 1.0 - 0.35 * (debt_to_annual_income - DEBT_TO_ANNUAL_INCOME_LOW) / span
        if debt_to_annual_income <= DEBT_TO_ANNUAL_INCOME_HIGH:
            span = DEBT_TO_ANNUAL_INCOME_HIGH - DEBT_TO_ANNUAL_INCOME_MODERATE
            return 0.65 - 0.45 * (debt_to_annual_income - DEBT_TO_ANNUAL_INCOME_MODERATE) / span
        return max(0.0, 0.20 - 0.05 * (debt_to_annual_income - DEBT_TO_ANNUAL_INCOME_HIGH))

    def _score_emergency(self, progress: float) -> float:
        return clamp(progress, 0.0, 1.0)

    def _grade_from_score(self, score: float) -> str:
        for threshold, grade in GRADE_THRESHOLDS:
            if score >= threshold:
                return grade
        return "D"
