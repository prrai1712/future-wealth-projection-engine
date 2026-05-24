"""Salary band classification engine."""

from __future__ import annotations

from dataclasses import dataclass

from apps.wealth_projection.constants.salary_band_config import (
    SALARY_BANDS,
    SalaryBandDefinition,
)


@dataclass(frozen=True)
class SalaryBandResult:
    """Result of salary band classification."""

    band: str
    label: str
    lifestyle_category: str
    min_salary: float
    max_salary: float | None


class SalaryBandCalculator:
    """Classifies monthly salary into intelligent income bands."""

    def calculate(self, salary: float) -> SalaryBandResult:
        """
        Determine salary band for the given monthly in-hand salary.

        Salaries below the minimum band floor are mapped to Band A.
        """
        band_def = self._resolve_band(salary)
        return SalaryBandResult(
            band=band_def.band,
            label=band_def.label,
            lifestyle_category=band_def.lifestyle_category,
            min_salary=band_def.min_salary,
            max_salary=band_def.max_salary,
        )

    def _resolve_band(self, salary: float) -> SalaryBandDefinition:
        if salary < SALARY_BANDS[0].min_salary:
            return SALARY_BANDS[0]

        for band_def in SALARY_BANDS:
            upper = band_def.max_salary
            if upper is None:
                if salary >= band_def.min_salary:
                    return band_def
            elif band_def.min_salary <= salary < upper:
                return band_def

        return SALARY_BANDS[-1]
