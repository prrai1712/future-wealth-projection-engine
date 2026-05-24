"""Structured API response builder."""

from __future__ import annotations

from typing import Any

from apps.wealth_projection.constants.city_config import get_city_profile
from apps.wealth_projection.services.calculators.emergency_fund_calculator import (
    EmergencyFundResult,
)
from apps.wealth_projection.services.calculators.expense_calculator import ExpenseBreakdown
from apps.wealth_projection.services.calculators.investment_calculator import (
    InvestmentAnalysisResult,
)
from apps.wealth_projection.services.calculators.loan_calculator import LoanAnalysisResult
from apps.wealth_projection.services.calculators.projection_calculator import FullProjectionResult
from apps.wealth_projection.services.calculators.salary_band_calculator import SalaryBandResult
from apps.wealth_projection.services.calculators.wealth_score_calculator import WealthScoreResult


class ResponseBuilder:
    """Assembles the complete projection API response payload."""

    def build(
        self,
        *,
        salary: float,
        city: str,
        loan_amount: float,
        salary_band: SalaryBandResult,
        expenses: ExpenseBreakdown,
        loan: LoanAnalysisResult,
        emergency: EmergencyFundResult,
        investment: InvestmentAnalysisResult,
        wealth_score: WealthScoreResult,
        projections: FullProjectionResult,
        summary: str,
    ) -> dict[str, Any]:
        city_display = get_city_profile(city).display_name

        return {
            "input": {
                "salary": salary,
                "city": city,
                "city_display_name": city_display,
                "loan_amount": loan_amount,
            },
            "salary_band": {
                "band": salary_band.band,
                "label": salary_band.label,
                "lifestyle_category": salary_band.lifestyle_category,
            },
            "expense_breakdown": expenses.to_dict(),
            "loan_analysis": loan.to_dict(),
            "emergency_fund": {
                k: v
                for k, v in emergency.to_dict().items()
                if k != "essential_monthly_expenses"
            },
            "investment_analysis": investment.to_dict(),
            "wealth_score": wealth_score.to_dict(),
            "projection_6_months": projections.projection_6_months.to_dict(),
            "projection_12_months": projections.projection_12_months.to_dict(),
            "projection_24_months": projections.projection_24_months.to_dict(),
            "summary": summary,
        }
