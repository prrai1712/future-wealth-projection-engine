"""
City configuration for cost-of-living and rent estimation.

All city-specific values live here — no hardcoded city logic in calculators.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class CityProfile:
    """Cost profile for a supported city."""

    rent_min: float
    rent_max: float
    cost_multiplier: float
    display_name: str


CITY_CONFIG: Final[dict[str, CityProfile]] = {
    "bangalore": CityProfile(
        rent_min=12000,
        rent_max=35000,
        cost_multiplier=1.15,
        display_name="Bangalore",
    ),
    "hyderabad": CityProfile(
        rent_min=8000,
        rent_max=25000,
        cost_multiplier=1.00,
        display_name="Hyderabad",
    ),
    "pune": CityProfile(
        rent_min=9000,
        rent_max=28000,
        cost_multiplier=1.05,
        display_name="Pune",
    ),
    "gurgaon": CityProfile(
        rent_min=12000,
        rent_max=35000,
        cost_multiplier=1.20,
        display_name="Gurgaon",
    ),
    "noida": CityProfile(
        rent_min=9000,
        rent_max=28000,
        cost_multiplier=1.05,
        display_name="Noida",
    ),
}


def get_supported_cities() -> list[str]:
    """Return list of supported city keys."""
    return sorted(CITY_CONFIG.keys())


def get_city_profile(city: str) -> CityProfile:
    """
    Resolve city profile by normalized key.

    Raises:
        KeyError: If city is not supported.
    """
    normalized = city.strip().lower()
    if normalized not in CITY_CONFIG:
        raise KeyError(
            f"City '{city}' is not supported. "
            f"Supported cities: {', '.join(get_supported_cities())}."
        )
    return CITY_CONFIG[normalized]
