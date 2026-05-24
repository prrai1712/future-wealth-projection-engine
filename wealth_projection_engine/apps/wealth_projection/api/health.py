"""Health check endpoint for deployment platforms."""

from django.http import JsonResponse
from django.views import View


class HealthCheckView(View):
    """Simple liveness probe for Railway / load balancers."""

    def get(self, request):
        return JsonResponse({"status": "ok", "service": "future-wealth-projection-engine"})
