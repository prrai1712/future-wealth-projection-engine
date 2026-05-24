"""Humanized monthly expense estimation engine."""

from __future__ import annotations

from dataclasses import dataclass, field

from apps.wealth_projection.constants.city_config import get_city_profile
from apps.wealth_projection.constants.projection_config import (
    ESSENTIAL_EXPENSE_CATEGORIES,
    EXPENSE_PERCENTAGES_BY_BAND,
)
from apps.wealth_projection.services.calculators.rent_calculator import RentCalculator
from apps.wealth_projection.services.calculators.salary_band_calculator import (
    SalaryBandCalculator,
)
from apps.wealth_projection.utils.math_utils import round_currency


@dataclass(frozen=True)
class ExpenseBreakdown:
    """Monthly expense breakdown by category."""

    rent: float
    food: float
    utilities: float
    transportation: float
    entertainment: float
    shopping: float
    health: float
    subscriptions: float
    miscellaneous: float
    total_monthly_expenses: float
    essential_monthly_expenses: float
    cost_multiplier: float = 1.0
    categories: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, float]:
        return {
            "rent": self.rent,
            "food": self.food,
            "utilities": self.utilities,
            "transportation": self.transportation,
            "entertainment": self.entertainment,
            "shopping": self.shopping,
            "health": self.health,
            "subscriptions": self.subscriptions,
            "miscellaneous": self.miscellaneous,
            "total_monthly_expenses": self.total_monthly_expenses,
            "essential_monthly_expenses": self.essential_monthly_expenses,
        }


class ExpenseCalculator:
    """Estimates living expenses from salary, city, and salary band."""

    def __init__(
        self,
        rent_calculator: RentCalculator | None = None,
        salary_band_calculator: SalaryBandCalculator | None = None,
    ) -> None:
        self._rent_calculator = rent_calculator or RentCalculator()
        self._salary_band_calculator = salary_band_calculator or SalaryBandCalculator()

    def calculate(self, salary: float, city: str) -> ExpenseBreakdown:
        band = self._salary_band_calculator.calculate(salary)
        city_profile = get_city_profile(city)
        percentages = EXPENSE_PERCENTAGES_BY_BAND[band.band]

        rent_result = self._rent_calculator.calculate(salary, city)
        rent = round_currency(rent_result.monthly_rent)

        multiplier = city_profile.cost_multiplier
        food = round_currency(salary * percentages["food"] * multiplier)
        utilities = round_currency(salary * percentages["utilities"] * multiplier)
        transportation = round_currency(salary * percentages["transportation"] * multiplier)
        entertainment = round_currency(salary * percentages["entertainment"] * multiplier)
        shopping = round_currency(salary * percentages["shopping"] * multiplier)
        health = round_currency(salary * percentages["health"] * multiplier)
        subscriptions = round_currency(salary * percentages["subscriptions"] * multiplier)
        miscellaneous = round_currency(salary * percentages["miscellaneous"] * multiplier)

        total = round_currency(
            rent
            + food
            + utilities
            + transportation
            + entertainment
            + shopping
            + health
            + subscriptions
            + miscellaneous
        )

        essential = round_currency(
            sum(
                {
                    "rent": rent,
                    "food": food,
                    "utilities": utilities,
                    "transportation": transportation,
                }[cat]
                for cat in ESSENTIAL_EXPENSE_CATEGORIES
            )
        )

        return ExpenseBreakdown(
            rent=rent,
            food=food,
            utilities=utilities,
            transportation=transportation,
            entertainment=entertainment,
            shopping=shopping,
            health=health,
            subscriptions=subscriptions,
            miscellaneous=miscellaneous,
            total_monthly_expenses=total,
            essential_monthly_expenses=essential,
            cost_multiplier=multiplier,
            categories={
                "rent": rent,
                "food": food,
                "utilities": utilities,
                "transportation": transportation,
                "entertainment": entertainment,
                "shopping": shopping,
                "health": health,
                "subscriptions": subscriptions,
                "miscellaneous": miscellaneous,
            },
        )
