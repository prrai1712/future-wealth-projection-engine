"""Pydantic request validation schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from apps.wealth_projection.constants.city_config import get_supported_cities


class ProjectionRequestSchema(BaseModel):
    """Validated projection request payload."""

    salary: float = Field(..., gt=0, description="Monthly in-hand salary in INR")
    city: str = Field(..., min_length=1, description="Current city of residence")
    loan_amount: float = Field(
        default=0.0,
        ge=0,
        description="Total outstanding loan amount in INR",
    )

    @field_validator("city")
    @classmethod
    def validate_city(cls, value: str) -> str:
        normalized = value.strip().lower()
        supported = get_supported_cities()
        if normalized not in supported:
            raise ValueError(
                f"Unsupported city '{value}'. "
                f"Supported cities are: {', '.join(supported)}."
            )
        return normalized

    @field_validator("salary")
    @classmethod
    def validate_salary(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("Salary must be greater than zero.")
        return value
