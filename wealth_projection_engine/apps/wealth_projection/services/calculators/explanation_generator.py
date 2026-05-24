"""AI-style financial explanation generator (template-based, no LLM)."""

from __future__ import annotations

from dataclasses import dataclass

from apps.wealth_projection.constants.city_config import get_city_profile
from apps.wealth_projection.services.calculators.emergency_fund_calculator import (
    EmergencyFundResult,
)
from apps.wealth_projection.services.calculators.expense_calculator import ExpenseBreakdown
from apps.wealth_projection.services.calculators.investment_calculator import (
    InvestmentAnalysisResult,
)
from apps.wealth_projection.services.calculators.loan_calculator import LoanAnalysisResult
from apps.wealth_projection.services.calculators.projection_calculator import (
    ProjectionHorizonResult,
)
from apps.wealth_projection.services.calculators.salary_band_calculator import SalaryBandResult
from apps.wealth_projection.services.calculators.wealth_score_calculator import WealthScoreResult
from apps.wealth_projection.utils.financial_utils import format_indian_currency


@dataclass(frozen=True)
class ExplanationContext:
    """All data needed to generate advisor-style narrative."""

    salary: float
    city: str
    loan_amount: float
    salary_band: SalaryBandResult
    expenses: ExpenseBreakdown
    loan: LoanAnalysisResult
    emergency: EmergencyFundResult
    investment: InvestmentAnalysisResult
    wealth_score: WealthScoreResult
    projection_12_months: ProjectionHorizonResult


class ExplanationGenerator:
    """Generates professional, humanized financial advisor explanations."""

    def generate(self, context: ExplanationContext) -> str:
        city_name = get_city_profile(context.city).display_name
        paragraphs = [
            self._opening(context, city_name),
            self._expense_paragraph(context, city_name),
            self._savings_debt_paragraph(context),
            self._investment_paragraph(context),
            self._projection_paragraph(context),
            self._score_paragraph(context),
            self._closing(context, city_name),
        ]
        return "\n\n".join(p for p in paragraphs if p)

    def _opening(self, ctx: ExplanationContext, city_name: str) -> str:
        return (
            f"Based on your monthly in-hand salary of {format_indian_currency(ctx.salary)} "
            f"and residence in {city_name}, you fall into the "
            f"'{ctx.salary_band.label}' income segment (Band {ctx.salary_band.band}). "
            f"For a single working professional, this typically supports a "
            f"{ctx.salary_band.lifestyle_category.lower()} lifestyle in your city."
        )

    def _expense_paragraph(self, ctx: ExplanationContext, city_name: str) -> str:
        total = format_indian_currency(ctx.expenses.total_monthly_expenses)
        rent = format_indian_currency(ctx.expenses.rent)
        return (
            f"Your estimated monthly living cost in {city_name} is approximately {total}, "
            f"including an estimated rent of {rent}. "
            f"Essential expenses (rent, food, utilities, and transport) account for "
            f"{format_indian_currency(ctx.expenses.essential_monthly_expenses)} per month — "
            f"this forms the foundation of your financial plan."
        )

    def _savings_debt_paragraph(self, ctx: ExplanationContext) -> str:
        surplus = ctx.salary - ctx.expenses.total_monthly_expenses
        surplus_fmt = format_indian_currency(max(0, surplus))

        if ctx.loan_amount <= 0:
            return (
                f"With no outstanding loans, you have a clean balance sheet and "
                f"approximately {surplus_fmt} in monthly surplus after living expenses. "
                f"This gives you strong flexibility to build reserves and grow investments."
            )

        debt_tone = self._debt_tone(ctx)
        payoff = ctx.loan.payoff_months
        payoff_text = (
            f"approximately {int(payoff)} months"
            if isinstance(payoff, (int, float)) and payoff != float("inf")
            else "an extended timeline — consider accelerating repayments"
        )

        return (
            f"After expenses, your monthly surplus is approximately {surplus_fmt}. "
            f"{debt_tone} "
            f"With a recommended debt repayment of "
            f"{format_indian_currency(ctx.loan.monthly_payment)} per month, "
            f"your loan could be fully cleared in {payoff_text}."
        )

    def _debt_tone(self, ctx: ExplanationContext) -> str:
        ratio = ctx.loan_amount / (ctx.salary * 12) if ctx.salary else 0
        if ratio <= 0.5:
            return "Your debt exposure is relatively light compared to your annual income."
        if ratio <= 1.5:
            return "You carry moderate debt exposure that is manageable with disciplined repayment."
        return "Your debt load is significant — prioritizing repayment will strengthen your financial position."

    def _investment_paragraph(self, ctx: ExplanationContext) -> str:
        monthly = ctx.investment.available_for_investment
        if monthly <= 0:
            return (
                "At current expense and obligation levels, investable surplus is limited. "
                "Focus on optimizing expenses and building your emergency fund first."
            )

        profile = ctx.investment.profiles[ctx.investment.recommended_profile]
        return (
            f"You have healthy investment potential. By consistently investing "
            f"{format_indian_currency(monthly)} each month in a "
            f"{profile.profile.lower()} portfolio "
            f"(~{int(profile.annual_return_rate * 100)}% expected annual return), "
            f"you can build long-term wealth while maintaining lifestyle balance."
        )

    def _projection_paragraph(self, ctx: ExplanationContext) -> str:
        p = ctx.projection_12_months
        return (
            f"Following this roadmap, your projected net worth after one year could reach "
            f"approximately {format_indian_currency(p.net_worth)}, comprising "
            f"{format_indian_currency(p.cash_saved)} in savings, "
            f"{format_indian_currency(p.investment_value)} in investments, and "
            f"{format_indian_currency(p.remaining_debt)} in remaining debt."
        )

    def _score_paragraph(self, ctx: ExplanationContext) -> str:
        return (
            f"Your overall financial health score is {int(ctx.wealth_score.score)}/100, "
            f"placing you in the '{ctx.wealth_score.grade}' category. "
            f"This reflects your savings discipline, investment capacity, debt profile, "
            f"and emergency preparedness."
        )

    def _closing(self, ctx: ExplanationContext, city_name: str) -> str:
        ef_months = ctx.emergency.fund_completion_months
        if ef_months == 0:
            ef_text = "Your emergency fund target is already within reach."
        elif ef_months == float("inf"):
            ef_text = "Building your emergency fund should be a near-term priority."
        else:
            ef_text = (
                f"Building a 6-month emergency reserve of "
                f"{format_indian_currency(ctx.emergency.target_fund)} "
                f"is achievable in about {int(ef_months)} months at your current pace."
            )

        return (
            f"{ef_text} Staying consistent with this plan in {city_name} will compound "
            f"your wealth over the next 6, 12, and 24 months."
        )
