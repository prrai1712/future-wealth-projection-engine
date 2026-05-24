"""Net worth projection engine with month-by-month simulation."""

from __future__ import annotations

from dataclasses import dataclass

from apps.wealth_projection.constants.projection_config import (
    INVESTMENT_PROFILES,
    PROJECTION_HORIZONS_MONTHS,
)
from apps.wealth_projection.utils.financial_utils import monthly_rate_from_annual
from apps.wealth_projection.utils.math_utils import round_currency


@dataclass(frozen=True)
class MonthlySnapshot:
    """Financial state at a given month."""

    month: int
    cash_saved: float
    investment_value: float
    remaining_debt: float
    emergency_fund_balance: float
    net_worth: float


@dataclass(frozen=True)
class ProjectionHorizonResult:
    """Projection at a specific time horizon."""

    months: int
    cash_saved: float
    investment_value: float
    remaining_debt: float
    net_worth: float
    emergency_fund_balance: float

    def to_dict(self) -> dict[str, float | int]:
        return {
            "months": self.months,
            "cash_saved": self.cash_saved,
            "investment_value": self.investment_value,
            "remaining_debt": self.remaining_debt,
            "net_worth": self.net_worth,
            "emergency_fund_balance": self.emergency_fund_balance,
        }


@dataclass(frozen=True)
class FullProjectionResult:
    """Projections at 6, 12, and 24 month horizons."""

    projection_6_months: ProjectionHorizonResult
    projection_12_months: ProjectionHorizonResult
    projection_24_months: ProjectionHorizonResult
    snapshots: list[MonthlySnapshot]


class ProjectionCalculator:
    """
    Simulates monthly cash flows to project net worth.

    Net Worth = Cash Savings + Investment Value - Remaining Debt
    (Emergency fund is part of cash savings)
    """

    def calculate(
        self,
        salary: float,
        total_monthly_expenses: float,
        loan_amount: float,
        monthly_loan_payment: float,
        emergency_contribution: float,
        monthly_investment: float,
        investment_profile_key: str,
        emergency_target: float,
    ) -> FullProjectionResult:
        profile = INVESTMENT_PROFILES.get(
            investment_profile_key,
            INVESTMENT_PROFILES["balanced"],
        )
        monthly_return = monthly_rate_from_annual(profile.annual_return)

        max_months = max(PROJECTION_HORIZONS_MONTHS)
        snapshots: list[MonthlySnapshot] = []

        cash_pool = 0.0
        investment_balance = 0.0
        debt_balance = loan_amount
        emergency_balance = 0.0

        for month in range(1, max_months + 1):
            surplus = salary - total_monthly_expenses

            # Debt payment
            debt_payment = min(monthly_loan_payment, debt_balance) if debt_balance > 0 else 0.0
            debt_balance = round_currency(max(0.0, debt_balance - debt_payment))

            # Emergency fund (until target)
            ef_contrib = emergency_contribution
            if emergency_balance >= emergency_target:
                ef_contrib = 0.0
            else:
                room = emergency_target - emergency_balance
                ef_contrib = min(ef_contrib, room)
            emergency_balance = round_currency(emergency_balance + ef_contrib)

            # Investment from remaining surplus after debt and emergency
            remaining = surplus - debt_payment - ef_contrib
            invest_amount = min(monthly_investment, max(0.0, remaining))

            investment_balance = round_currency(
                (investment_balance * (1.0 + monthly_return)) + invest_amount
            )

            # Residual cash savings (non-invested surplus)
            cash_add = max(0.0, remaining - invest_amount)
            cash_pool = round_currency(cash_pool + cash_add + ef_contrib)

            # Total liquid cash includes emergency allocation
            total_cash = round_currency(cash_pool)

            net_worth = round_currency(
                total_cash + investment_balance - debt_balance
            )

            snapshots.append(
                MonthlySnapshot(
                    month=month,
                    cash_saved=total_cash,
                    investment_value=investment_balance,
                    remaining_debt=debt_balance,
                    emergency_fund_balance=emergency_balance,
                    net_worth=net_worth,
                )
            )

        horizon_results = {
            months: self._snapshot_to_horizon(snapshots[months - 1], months)
            for months in PROJECTION_HORIZONS_MONTHS
        }

        return FullProjectionResult(
            projection_6_months=horizon_results[6],
            projection_12_months=horizon_results[12],
            projection_24_months=horizon_results[24],
            snapshots=snapshots,
        )

    def _snapshot_to_horizon(
        self, snapshot: MonthlySnapshot, months: int
    ) -> ProjectionHorizonResult:
        return ProjectionHorizonResult(
            months=months,
            cash_saved=snapshot.cash_saved,
            investment_value=snapshot.investment_value,
            remaining_debt=snapshot.remaining_debt,
            net_worth=snapshot.net_worth,
            emergency_fund_balance=snapshot.emergency_fund_balance,
        )
