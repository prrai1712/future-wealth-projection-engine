from django.contrib import admin

from apps.wealth_projection.models import ProjectionRequest


@admin.register(ProjectionRequest)
class ProjectionRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "city", "salary", "loan_amount", "wealth_score", "financial_grade", "created_at")
    list_filter = ("city", "financial_grade")
    search_fields = ("city",)
    readonly_fields = ("created_at", "response_payload")
