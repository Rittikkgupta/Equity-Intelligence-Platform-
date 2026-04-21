from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

from app.models.equity import (
    AlertItem,
    EquityDashboard,
    EquityGrant,
    EquityWorkspace,
    ParsedDocument,
    Recommendation,
    ScenarioComparison,
    TaxProfile,
)
from app.services.alert_service import alert_service
from app.services.recommendation_service import recommendation_service
from app.services.tax_service import tax_service


import json
import os
from pathlib import Path

class EquityWorkspaceService:
    def __init__(self):
        self._storage_dir = Path("data/workspaces")
        self._storage_dir.mkdir(parents=True, exist_ok=True)
        self._workspaces: Dict[str, EquityWorkspace] = {}
        self._load_all_workspaces()
        if "default_user" not in self._workspaces:
            self._seed_demo_workspace()

    def _get_storage_path(self, user_id: str) -> Path:
        return self._storage_dir / f"{user_id}.json"

    def _save_workspace(self, user_id: str):
        workspace = self._workspaces.get(user_id)
        if not workspace:
            return
        path = self._get_storage_path(user_id)
        with path.open("w") as f:
            f.write(workspace.model_dump_json(indent=2))

    def _load_all_workspaces(self):
        for file_path in self._storage_dir.glob("*.json"):
            user_id = file_path.stem
            try:
                with file_path.open("r") as f:
                    data = json.load(f)
                    self._workspaces[user_id] = EquityWorkspace.model_validate(data)
            except Exception as e:
                print(f"Failed to load workspace for {user_id}: {e}")

    def get_workspace(self, user_id: str) -> EquityWorkspace:
        if user_id not in self._workspaces:
            self._workspaces[user_id] = EquityWorkspace(user_id=user_id)
            self._save_workspace(user_id)
        return self._workspaces[user_id]

    def upsert_tax_profile(self, user_id: str, profile: TaxProfile) -> EquityWorkspace:
        workspace = self.get_workspace(user_id)
        workspace.tax_profile = profile
        self._save_workspace(user_id)
        return workspace

    def replace_grants(self, user_id: str, grants: List[EquityGrant]) -> EquityWorkspace:
        workspace = self.get_workspace(user_id)
        workspace.grants = grants
        self._save_workspace(user_id)
        return workspace

    def add_grants(self, user_id: str, grants: List[EquityGrant]) -> EquityWorkspace:
        workspace = self.get_workspace(user_id)
        grant_map = {grant.grant_id: grant for grant in workspace.grants}
        for grant in grants:
            grant_map[grant.grant_id] = grant
        workspace.grants = list(grant_map.values())
        self._save_workspace(user_id)
        return workspace

    def attach_document(self, user_id: str, document: ParsedDocument) -> EquityWorkspace:
        workspace = self.get_workspace(user_id)
        workspace.documents = [document] + workspace.documents[:9]
        if document.extracted_grants:
            self.add_grants(user_id, document.extracted_grants)
        self._save_workspace(user_id)
        return workspace

    def build_dashboard(self, user_id: str) -> EquityDashboard:
        workspace = self.get_workspace(user_id)
        total_value = sum(grant.total_current_value for grant in workspace.grants)
        vested_value = sum(grant.vested_value for grant in workspace.grants)
        unvested_value = sum(grant.unvested_shares * grant.current_share_price for grant in workspace.grants)
        exercisable_value = sum(grant.intrinsic_value for grant in workspace.grants)

        company_totals: Dict[str, float] = {}
        for grant in workspace.grants:
            company_totals.setdefault(grant.company_name, 0.0)
            company_totals[grant.company_name] += grant.total_current_value

        company_exposure = {
            company: (value / total_value * 100 if total_value else 0.0)
            for company, value in company_totals.items()
        }
        concentration_risk = max(company_exposure.values(), default=0.0)

        today = date.today()
        upcoming_vesting = sorted(
            [
                grant
                for grant in workspace.grants
                if grant.next_vesting_date and 0 <= (grant.next_vesting_date - today).days <= 120
            ],
            key=lambda grant: grant.next_vesting_date,
        )

        dashboard = EquityDashboard(
            user_id=user_id,
            total_holdings_value=total_value,
            vested_value=vested_value,
            unvested_value=unvested_value,
            exercisable_value=exercisable_value,
            concentration_risk=concentration_risk,
            company_exposure=company_exposure,
            upcoming_vesting=upcoming_vesting,
            grants=workspace.grants,
            tax_profile=workspace.tax_profile,
            documents=workspace.documents,
            alerts=[],
        )
        dashboard.alerts = alert_service.build_alerts(dashboard)
        return dashboard

    def get_recommendation(self, user_id: str) -> Recommendation:
        dashboard = self.build_dashboard(user_id)
        return recommendation_service.generate(dashboard)

    def compare_scenario(
        self,
        user_id: str,
        scenario_name: str,
        sale_price: Optional[float] = None,
        shares_to_sell: Optional[float] = None,
        target_grant_ids: Optional[List[str]] = None,
    ) -> ScenarioComparison:
        workspace = self.get_workspace(user_id)
        grants = workspace.grants
        if target_grant_ids:
            grants = [grant for grant in grants if grant.grant_id in set(target_grant_ids)]

        estimate = tax_service.estimate_sale(
            grants,
            workspace.tax_profile,
            sale_price=sale_price,
            shares_to_sell=shares_to_sell,
        )

        total_vested_shares = sum(grant.vested_shares for grant in grants)
        shares = min(shares_to_sell or total_vested_shares, total_vested_shares) if total_vested_shares else 0.0
        realized_value = (sale_price or 0.0) * shares if sale_price else sum(
            grant.current_share_price * (grant.vested_shares / total_vested_shares * shares)
            for grant in grants
        ) if total_vested_shares else 0.0

        total_value = sum(grant.total_current_value for grant in workspace.grants)
        remaining_value = max(total_value - realized_value, 0.0)
        concentration_after = 0.0
        if remaining_value > 0 and workspace.grants:
            company_values = {}
            for grant in workspace.grants:
                company_values.setdefault(grant.company_name, 0.0)
                company_values[grant.company_name] += grant.total_current_value
            concentration_after = max(company_values.values(), default=0.0) / max(remaining_value, 1.0) * 100
            concentration_after = min(concentration_after, 100.0)

        return ScenarioComparison(
            scenario_name=scenario_name,
            sale_price=sale_price or (grants[0].current_share_price if grants else 0.0),
            shares_to_sell=shares,
            estimated_gross_proceeds=realized_value,
            estimated_tax=estimate.total_tax,
            estimated_net_proceeds=estimate.net_proceeds,
            concentration_after_sale=concentration_after,
            narrative=(
                f"The {scenario_name} scenario models selling {shares:,.0f} vested shares and "
                f"would generate approximately ${estimate.net_proceeds:,.0f} after estimated taxes."
            ),
        )

    def _seed_demo_workspace(self):
        demo_grants = [
            EquityGrant(
                grant_id="NSEM-ISO-2023-01",
                company_name="Northstar Electric Mobility, Inc.",
                ticker="NSEM",
                grant_type="ISO",
                granted_shares=12000,
                vested_shares=4800,
                unvested_shares=7200,
                strike_price=12.50,
                current_share_price=28.40,
                fair_market_value_at_vest=22.10,
                grant_date=date(2023, 3, 15),
                vesting_start_date=date(2023, 6, 15),
                next_vesting_date=date(2026, 6, 15),
                expiration_date=date(2033, 3, 15),
                notes="Core executive option grant with quarterly vesting.",
            ),
            EquityGrant(
                grant_id="NSEM-RSU-2024-02",
                company_name="Northstar Electric Mobility, Inc.",
                ticker="NSEM",
                grant_type="RSU",
                granted_shares=6000,
                vested_shares=1500,
                unvested_shares=4500,
                strike_price=0.0,
                current_share_price=28.40,
                fair_market_value_at_vest=24.75,
                grant_date=date(2024, 2, 1),
                vesting_start_date=date(2024, 5, 1),
                next_vesting_date=date(2026, 5, 1),
                expiration_date=None,
                notes="Retention RSU award linked to leadership milestones.",
            ),
        ]
        workspace = EquityWorkspace(user_id="default_user")
        workspace.grants = demo_grants
        self._workspaces["default_user"] = workspace
        self._save_workspace("default_user")


equity_workspace_service = EquityWorkspaceService()
