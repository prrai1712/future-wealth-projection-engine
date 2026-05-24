"""Investment capacity and growth projection engine."""

from __future__ import annotations

from dataclasses import dataclass

from apps.wealth_projection.constants.projection_config import (
    DEFAULT_INVESTMENT_PROFILE,
    INVESTMENT_PROFILES,
)
from apps.wealth_projection.utils.financial_utils import future_value_monthly_contributions
from apps.wealth_projection.utils.math_utils import round_currency


@dataclass(frozen=True)
class InvestmentProfileResult:
    """Projection for a single investment risk profile."""

    profile: str
    annual_return_rate: float
    monthly_investment: float
    projected_value_6_months: float
    projected_value_12_months: float
    projected_value_24_months: float


@dataclass(frozen=True)
class InvestmentAnalysisResult:
    """Full investment analysis across risk profiles."""

    available_for_investment: float
    recommended_profile: str
    profiles: dict[str, InvestmentProfileResult]

    def to_dict(self) -> dict:
        return {
            "available_for_investment": self.available_for_investment,
            "recommended_profile": self.recommended_profile,
            "profiles": {
                key: {
                    "profile": p.profile,
                    "annual_return_rate": p.annual_return_rate,
                    "monthly_investment": p.monthly_investment,
                    "projected_value_6_months": p.projected_value_6_months,
                    "projected_value_12_months": p.projected_value_12_months,
                    "projected_value_24_months": p.projected_value_24_months,
                }
                for key, p in self.profiles.items()
            },
        }


class InvestmentCalculator:
    """
    Determines investable surplus and projects growth by risk profile.

    Available = salary - expenses - loan payment - emergency contribution
    """

    def calculate(
        self,
        salary: float,
        total_monthly_expenses: float,
        monthly_loan_payment: float,
        emergency_contribution: float,
        recommended_profile: str | None = None,
    ) -> InvestmentAnalysisResult:
        available = max(
            0.0,
            salary - total_monthly_expenses - monthly_loan_payment - emergency_contribution,
        )
        available = round_currency(available)
        profile_key = recommended_profile or self._recommend_profile(available, salary)

        profiles: dict[str, InvestmentProfileResult] = {}
        for key, profile_def in INVESTMENT_PROFILES.items():
            profiles[key] = InvestmentProfileResult(
                profile=profile_def.name,
                annual_return_rate=profile_def.annual_return,
                monthly_investment=available,
                projected_value_6_months=future_value_monthly_contributions(
                    available, profile_def.annual_return, 6
                ),
                projected_value_12_months=future_value_monthly_contributions(
                    available, profile_def.annual_return, 12
                ),
                projected_value_24_months=future_value_monthly_contributions(
                    available, profile_def.annual_return, 24
                ),
            )

        return InvestmentAnalysisResult(
            available_for_investment=available,
            recommended_profile=profile_key,
            profiles=profiles,
        )

    def _recommend_profile(self, available: float, salary: float) -> str:
        if salary <= 0:
            return DEFAULT_INVESTMENT_PROFILE
        ratio = available / salary
        if ratio >= 0.20:
            return "aggressive"
        if ratio >= 0.10:
            return "balanced"
        return "conservative"
