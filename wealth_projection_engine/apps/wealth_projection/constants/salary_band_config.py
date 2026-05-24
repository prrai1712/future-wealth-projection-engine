"""
Salary band configuration for lifestyle and expense modeling.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class SalaryBandDefinition:
    """Definition of a salary band."""

    band: str
    label: str
    lifestyle_category: str
    min_salary: float
    max_salary: float | None  # None = no upper cap


SALARY_BANDS: Final[list[SalaryBandDefinition]] = [
    SalaryBandDefinition(
        band="A",
        label="Entry Level Income",
        lifestyle_category="Essential Focused",
        min_salary=20_000,
        max_salary=40_000,
    ),
    SalaryBandDefinition(
        band="B",
        label="Growing Professional",
        lifestyle_category="Balanced Starter",
        min_salary=40_000,
        max_salary=75_000,
    ),
    SalaryBandDefinition(
        band="C",
        label="Upper Middle Income",
        lifestyle_category="Comfortable Urban",
        min_salary=75_000,
        max_salary=150_000,
    ),
    SalaryBandDefinition(
        band="D",
        label="High Income Professional",
        lifestyle_category="Premium Lifestyle",
        min_salary=150_000,
        max_salary=300_000,
    ),
    SalaryBandDefinition(
        band="E",
        label="Executive Income",
        lifestyle_category="Luxury Urban",
        min_salary=300_000,
        max_salary=None,
    ),
]

# Global salary anchors for rent interpolation across bands
SALARY_FLOOR: Final[float] = 20_000
SALARY_CEILING: Final[float] = 500_000
