"""
Models for wealth projection audit trail (optional persistence).

The core projection engine is stateless; models support future analytics.
"""

from django.db import models


class ProjectionRequest(models.Model):
    """Stores projection requests for analytics and audit."""

    salary = models.DecimalField(max_digits=12, decimal_places=2)
    city = models.CharField(max_length=64)
    loan_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    wealth_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    financial_grade = models.CharField(max_length=4, blank=True)
    response_payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["city", "created_at"]),
            models.Index(fields=["wealth_score"]),
        ]

    def __str__(self) -> str:
        return f"Projection {self.city} ₹{self.salary} @ {self.created_at:%Y-%m-%d}"
