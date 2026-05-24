"""Wealth projection API URL routes."""

from django.urls import path

from apps.wealth_projection.api.views import WealthProjectionView

urlpatterns = [
    path("projection/", WealthProjectionView.as_view(), name="wealth-projection"),
]
