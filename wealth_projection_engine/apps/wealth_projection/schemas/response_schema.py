"""Pydantic response schemas for structured API output."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class SalaryBandResponse(BaseModel):
    band: str
    label: str
    lifestyle_category: str


class ExpenseCategoryResponse(BaseModel):
    rent: float
    food: float
    utilities: float
    transportation: float
    entertainment: float
    shopping: float
    health: float
    subscriptions: float
    miscellaneous: float
    total_monthly_expenses: float
    essential_monthly_expenses: float


class LoanAnalysisResponse(BaseModel):
    outstanding_loan: float
    repayment_allocation_rate: float
    monthly_payment: float
    payoff_months: int | float
    remaining_loan_after_6_months: float
    remaining_loan_after_12_months: float
    remaining_loan_after_24_months: float


class EmergencyFundResponse(BaseModel):
    target_fund: float
    monthly_contribution: float
    fund_completion_months: int | float
    current_coverage_months: float


class InvestmentProfileResult(BaseModel):
    profile: str
    annual_return_rate: float
    monthly_investment: float
    projected_value_6_months: float
    projected_value_12_months: float
    projected_value_24_months: float


class InvestmentAnalysisResponse(BaseModel):
    available_for_investment: float
    recommended_profile: str
    profiles: dict[str, InvestmentProfileResult]


class WealthScoreResponse(BaseModel):
    score: float
    grade: str
    components: dict[str, float]


class HorizonProjectionResponse(BaseModel):
    months: int
    cash_saved: float
    investment_value: float
    remaining_debt: float
    net_worth: float
    emergency_fund_balance: float


class WealthProjectionResponse(BaseModel):
    input: dict[str, Any]
    salary_band: SalaryBandResponse
    expense_breakdown: ExpenseCategoryResponse
    loan_analysis: LoanAnalysisResponse
    emergency_fund: EmergencyFundResponse
    investment_analysis: InvestmentAnalysisResponse
    wealth_score: WealthScoreResponse
    projection_6_months: HorizonProjectionResponse
    projection_12_months: HorizonProjectionResponse
    projection_24_months: HorizonProjectionResponse
    summary: str = Field(..., description="Advisor-style narrative summary")
