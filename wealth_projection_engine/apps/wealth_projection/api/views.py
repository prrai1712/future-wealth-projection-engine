"""API views for wealth projection."""

from __future__ import annotations

from pydantic import ValidationError as PydanticValidationError
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.wealth_projection.models import ProjectionRequest
from apps.wealth_projection.serializers.projection_serializer import ProjectionRequestSerializer
from apps.wealth_projection.services.wealth_projection_service import WealthProjectionService


class WealthProjectionView(APIView):
    """
    POST /api/v1/projection/

    Generates a complete financial roadmap from salary, city, and loan amount.
    """

    def post(self, request: Request) -> Response:
        serializer = ProjectionRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"success": False, "errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        service = WealthProjectionService()

        try:
            result = service.generate_projection(
                salary=float(data["salary"]),
                city=data["city"],
                loan_amount=float(data.get("loan_amount", 0)),
            )
        except PydanticValidationError as exc:
            return Response(
                {"success": False, "errors": exc.errors()},
                status=status.HTTP_400_BAD_REQUEST,
            )

        self._persist_request(data, result)

        return Response(
            {"success": True, "data": result},
            status=status.HTTP_200_OK,
        )

    def _persist_request(self, data: dict, result: dict) -> None:
        """Optionally persist projection for analytics."""
        try:
            ProjectionRequest.objects.create(
                salary=data["salary"],
                city=data["city"],
                loan_amount=data.get("loan_amount", 0),
                wealth_score=result.get("wealth_score", {}).get("score"),
                financial_grade=result.get("wealth_score", {}).get("grade", ""),
                response_payload=result,
            )
        except Exception:
            pass  # Non-blocking audit; projection still succeeds
