from __future__ import annotations

from datetime import date, datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field


GrantType = Literal["RSU", "ISO", "NSO", "ESPP"]
RecommendationAction = Literal["hold", "sell_now", "exercise_now", "wait"]
AlertSeverity = Literal["low", "medium", "high"]


class TaxProfile(BaseModel):
    jurisdiction: str = "US"
    annual_salary: float = 185000.0
    marginal_income_tax_rate: float = 0.37
    long_term_capital_gains_rate: float = 0.20
    state_tax_rate: float = 0.08
    amt_rate: float = 0.28
    exercise_budget: float = 75000.0


class EquityGrant(BaseModel):
    grant_id: str
    company_name: str
    ticker: Optional[str] = None
    grant_type: GrantType
    granted_shares: float
    vested_shares: float
    unvested_shares: float
    strike_price: float = 0.0
    current_share_price: float
    fair_market_value_at_vest: float = 0.0
    grant_date: Optional[date] = None
    vesting_start_date: Optional[date] = None
    next_vesting_date: Optional[date] = None
    expiration_date: Optional[date] = None
    notes: str = ""

    @property
    def total_current_value(self) -> float:
        return self.granted_shares * self.current_share_price

    @property
    def vested_value(self) -> float:
        return self.vested_shares * self.current_share_price

    @property
    def intrinsic_value(self) -> float:
        return max(self.current_share_price - self.strike_price, 0.0) * self.vested_shares


class ParsedDocument(BaseModel):
    document_id: str
    file_name: str
    document_type: str
    parsed_at: datetime
    company_name: Optional[str] = None
    ticker: Optional[str] = None
    summary: str
    extracted_metrics: Dict[str, str] = Field(default_factory=dict)
    extracted_grants: List[EquityGrant] = Field(default_factory=list)
    text_excerpt: str = ""


class AlertItem(BaseModel):
    title: str
    message: str
    severity: AlertSeverity
    due_date: Optional[date] = None


class Recommendation(BaseModel):
    action: RecommendationAction
    priority_score: int
    summary: str
    rationale: List[str] = Field(default_factory=list)


class ScenarioComparison(BaseModel):
    scenario_name: str
    sale_price: float
    shares_to_sell: float
    estimated_gross_proceeds: float
    estimated_tax: float
    estimated_net_proceeds: float
    concentration_after_sale: float
    narrative: str


class EquityDashboard(BaseModel):
    user_id: str
    total_holdings_value: float
    vested_value: float
    unvested_value: float
    exercisable_value: float
    concentration_risk: float
    company_exposure: Dict[str, float]
    upcoming_vesting: List[EquityGrant] = Field(default_factory=list)
    grants: List[EquityGrant] = Field(default_factory=list)
    tax_profile: TaxProfile
    documents: List[ParsedDocument] = Field(default_factory=list)
    alerts: List[AlertItem] = Field(default_factory=list)


class EquityWorkspace(BaseModel):
    user_id: str
    tax_profile: TaxProfile = Field(default_factory=TaxProfile)
    grants: List[EquityGrant] = Field(default_factory=list)
    documents: List[ParsedDocument] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)


class AskRequest(BaseModel):
    query: str
    user_id: str = "default_user"


class UploadDocumentResponse(BaseModel):
    user_id: str
    filename: str
    chunks_ingested: int
    parsed_document: ParsedDocument
    imported_grants: int


class UpsertGrantsRequest(BaseModel):
    user_id: str = "default_user"
    grants: List[EquityGrant]


class TaxProfileRequest(BaseModel):
    user_id: str = "default_user"
    profile: TaxProfile


class ScenarioRequest(BaseModel):
    user_id: str = "default_user"
    scenario_name: str = "sell_now"
    sale_price: Optional[float] = None
    shares_to_sell: Optional[float] = None
    target_grant_ids: List[str] = Field(default_factory=list)


class ReportRequest(BaseModel):
    user_id: str = "default_user"
    report_name: str = "equity_strategy_report"
