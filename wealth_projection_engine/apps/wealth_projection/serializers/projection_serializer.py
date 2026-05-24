"""DRF serializers for wealth projection API."""

from __future__ import annotations

from rest_framework import serializers

from apps.wealth_projection.constants.city_config import get_supported_cities


class ProjectionRequestSerializer(serializers.Serializer):
    """Validates incoming projection requests with meaningful error messages."""

    salary = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0.01,
        error_messages={
            "min_value": "Monthly salary must be greater than zero.",
            "invalid": "Please provide a valid monthly salary amount.",
        },
    )
    city = serializers.CharField(
        max_length=64,
        trim_whitespace=True,
        error_messages={
            "blank": "City is required.",
            "required": "City is required.",
        },
    )
    loan_amount = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        min_value=0,
        default=0,
        required=False,
        error_messages={
            "min_value": "Loan amount cannot be negative.",
            "invalid": "Please provide a valid loan amount.",
        },
    )

    def validate_city(self, value: str) -> str:
        normalized = value.strip().lower()
        supported = get_supported_cities()
        if normalized not in supported:
            raise serializers.ValidationError(
                f"'{value}' is not a supported city. "
                f"Choose from: {', '.join(supported)}."
            )
        return normalized

    def validate(self, attrs: dict) -> dict:
        salary = float(attrs["salary"])
        if salary <= 0:
            raise serializers.ValidationError({"salary": "Monthly salary must be greater than zero."})
        return attrs
