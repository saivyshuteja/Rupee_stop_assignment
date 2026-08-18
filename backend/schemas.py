from __future__ import annotations

from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, model_validator

RiskTolerance = Literal["low", "moderate", "high"]
Severity = Literal["high", "medium", "low"]
Category = Literal["allocation", "concentration", "overlap", "diversification", "risk", "performance", "suitability", "anomaly"]


class InvestorProfile(BaseModel):
    age: int | None = Field(default=None, ge=18, le=120)
    investment_goal: str | None = None
    investment_horizon_years: float | None = Field(default=None, ge=0)
    risk_tolerance: RiskTolerance | None = None
    monthly_income: float | None = Field(default=None, ge=0)
    investment_amount: float | None = Field(default=None, ge=0)
    expected_return: float | None = None
    liquidity_requirement: str | None = None
    existing_investments: list[str] | None = None


class PortfolioHolding(BaseModel):
    scheme_name: str = Field(min_length=2)
    folio_or_identifier: str | None = None
    category: str | None = None
    investment_amount: float = Field(ge=0)
    current_value: float = Field(gt=0)
    units: float | None = Field(default=None, ge=0)
    nav: float | None = Field(default=None, ge=0)
    purchase_date: date | None = None
    amc: str | None = None


class PortfolioRequest(BaseModel):
    investor: InvestorProfile | None = None
    holdings: list[PortfolioHolding] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def total_value_is_positive(self):
        if sum(item.current_value for item in self.holdings) <= 0:
            raise ValueError("Portfolio current value must be greater than zero")
        return self


class Evidence(BaseModel):
    fact: str
    source: str
    source_identifier: str | None = None
    confidence: float = Field(ge=0, le=1)
    calculated_by: str | None = None


class Insight(BaseModel):
    title: str
    category: Category
    severity: Severity
    finding: str
    why_it_matters: str
    evidence: list[Evidence]
    metrics: dict[str, float | str | int | None]
    investor_context: str
    confidence: float = Field(ge=0, le=1)
    actionability: str
    limitations: list[str] = []
    priority: int = Field(ge=1)


class PortfolioAnalysisResponse(BaseModel):
    portfolio_id: str | None = None
    portfolio_summary: dict[str, float | int]
    insights: list[Insight]
    data_quality: dict[str, str | list[str]]
    sources: list[str]
    llm_status: Literal["ok", "unavailable", "degraded"]
    disclaimer: str = "This is an analytical prototype, not financial advice."


class QueryRequest(BaseModel):
    portfolio_id: str = Field(min_length=1)
    question: str = Field(min_length=3, max_length=500)


class QueryResponse(BaseModel):
    answer: str
    evidence: list[Evidence]
    limitations: list[str] = []
