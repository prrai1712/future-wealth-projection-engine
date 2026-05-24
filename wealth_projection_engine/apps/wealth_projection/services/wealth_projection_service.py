"""Orchestrates the full wealth projection pipeline."""

from __future__ import annotations

from typing import Any

from apps.wealth_projection.schemas.request_schema import ProjectionRequestSchema
from apps.wealth_projection.services.builders.response_builder import ResponseBuilder
from apps.wealth_projection.services.calculators.emergency_fund_calculator import (
    EmergencyFundCalculator,
)
from apps.wealth_projection.services.calculators.explanation_generator import (
    ExplanationContext,
    ExplanationGenerator,
)
from apps.wealth_projection.services.calculators.expense_calculator import ExpenseCalculator
from apps.wealth_projection.services.calculators.investment_calculator import InvestmentCalculator
from apps.wealth_projection.services.calculators.loan_calculator import LoanCalculator
from apps.wealth_projection.services.calculators.projection_calculator import ProjectionCalculator
from apps.wealth_projection.services.calculators.salary_band_calculator import (
    SalaryBandCalculator,
)
from apps.wealth_projection.services.calculators.wealth_score_calculator import (
    WealthScoreCalculator,
)


class WealthProjectionService:
    """
    Main service layer for Future Wealth Projection Engine.

    Coordinates all calculators and builds the advisor-style response.
    """

    def __init__(
        self,
        salary_band_calculator: SalaryBandCalculator | None = None,
        expense_calculator: ExpenseCalculator | None = None,
        loan_calculator: LoanCalculator | None = None,
        emergency_fund_calculator: EmergencyFundCalculator | None = None,
        investment_calculator: InvestmentCalculator | None = None,
        projection_calculator: ProjectionCalculator | None = None,
        wealth_score_calculator: WealthScoreCalculator | None = None,
        explanation_generator: ExplanationGenerator | None = None,
        response_builder: ResponseBuilder | None = None,
    ) -> None:
        self._salary_band = salary_band_calculator or SalaryBandCalculator()
        self._expenses = expense_calculator or ExpenseCalculator()
        self._loan = loan_calculator or LoanCalculator()
        self._emergency = emergency_fund_calculator or EmergencyFundCalculator()
        self._investment = investment_calculator or InvestmentCalculator()
        self._projection = projection_calculator or ProjectionCalculator()
        self._wealth_score = wealth_score_calculator or WealthScoreCalculator()
        self._explanation = explanation_generator or ExplanationGenerator()
        self._response_builder = response_builder or ResponseBuilder()

    def generate_projection(
        self,
        salary: float,
        city: str,
        loan_amount: float,
    ) -> dict[str, Any]:
        """Run the complete projection pipeline and return structured response."""
        validated = ProjectionRequestSchema(
            salary=salary,
            city=city,
            loan_amount=loan_amount,
        )

        salary_band = self._salary_band.calculate(validated.salary)
        expenses = self._expenses.calculate(validated.salary, validated.city)
        loan = self._loan.calculate(
            validated.loan_amount,
            validated.salary,
            expenses.total_monthly_expenses,
        )
        emergency = self._emergency.calculate(
            essential_monthly_expenses=expenses.essential_monthly_expenses,
            salary=validated.salary,
            total_monthly_expenses=expenses.total_monthly_expenses,
            monthly_loan_payment=loan.monthly_payment,
        )
        investment = self._investment.calculate(
            salary=validated.salary,
            total_monthly_expenses=expenses.total_monthly_expenses,
            monthly_loan_payment=loan.monthly_payment,
            emergency_contribution=emergency.monthly_contribution,
        )

        recommended = investment.recommended_profile
        monthly_investment = investment.profiles[recommended].monthly_investment

        wealth_score = self._wealth_score.calculate(
            salary=validated.salary,
            total_monthly_expenses=expenses.total_monthly_expenses,
            monthly_investment=monthly_investment,
            loan_amount=validated.loan_amount,
            emergency_contribution=emergency.monthly_contribution,
            essential_monthly_expenses=expenses.essential_monthly_expenses,
            emergency_target=emergency.target_fund,
        )

        projections = self._projection.calculate(
            salary=validated.salary,
            total_monthly_expenses=expenses.total_monthly_expenses,
            loan_amount=validated.loan_amount,
            monthly_loan_payment=loan.monthly_payment,
            emergency_contribution=emergency.monthly_contribution,
            monthly_investment=monthly_investment,
            investment_profile_key=recommended,
            emergency_target=emergency.target_fund,
        )

        summary = self._explanation.generate(
            ExplanationContext(
                salary=validated.salary,
                city=validated.city,
                loan_amount=validated.loan_amount,
                salary_band=salary_band,
                expenses=expenses,
                loan=loan,
                emergency=emergency,
                investment=investment,
                wealth_score=wealth_score,
                projection_12_months=projections.projection_12_months,
            )
        )

        return self._response_builder.build(
            salary=validated.salary,
            city=validated.city,
            loan_amount=validated.loan_amount,
            salary_band=salary_band,
            expenses=expenses,
            loan=loan,
            emergency=emergency,
            investment=investment,
            wealth_score=wealth_score,
            projections=projections,
            summary=summary,
        )
