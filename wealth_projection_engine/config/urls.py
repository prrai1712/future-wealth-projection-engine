"""Root URL configuration."""

from django.contrib import admin
from django.urls import include, path

from apps.wealth_projection.api.health import HealthCheckView

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health"),
    path("admin/", admin.site.urls),
    path("api/v1/", include("apps.wealth_projection.api.urls")),
]
