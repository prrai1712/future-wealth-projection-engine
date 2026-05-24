"""Smart rent estimation engine using salary and city configuration."""

from __future__ import annotations

from dataclasses import dataclass

from apps.wealth_projection.constants.city_config import CityProfile, get_city_profile
from apps.wealth_projection.constants.projection_config import RENT_INTERPOLATION_EXPONENT
from apps.wealth_projection.constants.salary_band_config import SALARY_CEILING, SALARY_FLOOR
from apps.wealth_projection.utils.math_utils import power_interpolate, round_currency


@dataclass(frozen=True)
class RentResult:
    """Estimated monthly rent."""

    monthly_rent: float
    city: str
    rent_min: float
    rent_max: float
    salary_position: float


class RentCalculator:
    """
    Estimates rent by interpolating salary between city rent bounds.

    Uses power interpolation so lower salaries stay closer to rent_min
    and higher salaries approach rent_max (sqrt curve by default).
    """

    def calculate(self, salary: float, city: str) -> RentResult:
        profile = get_city_profile(city)
        rent = self._estimate_rent(salary, profile)
        position = self._salary_position(salary)
        return RentResult(
            monthly_rent=rent,
            city=city,
            rent_min=profile.rent_min,
            rent_max=profile.rent_max,
            salary_position=position,
        )

    def _estimate_rent(self, salary: float, profile: CityProfile) -> float:
        raw_rent = power_interpolate(
            value=salary,
            start=SALARY_FLOOR,
            end=SALARY_CEILING,
            out_min=profile.rent_min,
            out_max=profile.rent_max,
            exponent=RENT_INTERPOLATION_EXPONENT,
        )
        return round_currency(raw_rent)

    def _salary_position(self, salary: float) -> float:
        if SALARY_CEILING <= SALARY_FLOOR:
            return 0.0
        from apps.wealth_projection.utils.math_utils import clamp

        return clamp((salary - SALARY_FLOOR) / (SALARY_CEILING - SALARY_FLOOR), 0.0, 1.0)
