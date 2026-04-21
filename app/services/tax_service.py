from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from app.models.equity import EquityGrant, TaxProfile


@dataclass
class TaxEstimate:
    ordinary_income: float
    capital_gains: float
    amt_exposure: float
    total_tax: float
    net_proceeds: float


class TaxService:
    def estimate_sale(
        self,
        grants: Iterable[EquityGrant],
        profile: TaxProfile,
        sale_price: float | None = None,
        shares_to_sell: float | None = None,
    ) -> TaxEstimate:
        grants = list(grants)
        if not grants:
            return TaxEstimate(0.0, 0.0, 0.0, 0.0, 0.0)

        total_vested_shares = sum(grant.vested_shares for grant in grants)
        if total_vested_shares <= 0:
            return TaxEstimate(0.0, 0.0, 0.0, 0.0, 0.0)

        shares = min(shares_to_sell or total_vested_shares, total_vested_shares)
        blended_price = sale_price or self._blended_price(grants)
        blended_strike = self._blended_strike(grants)
        blended_fmv = self._blended_fmv(grants)

        ordinary_income = 0.0
        capital_gains = 0.0
        amt_exposure = 0.0

        for grant in grants:
            share_ratio = grant.vested_shares / total_vested_shares
            allocated_shares = shares * share_ratio

            if grant.grant_type == "RSU":
                ordinary_income += allocated_shares * blended_price
            else:
                option_spread = max(blended_price - grant.strike_price, 0.0)
                ordinary_income += allocated_shares * option_spread
                if grant.grant_type == "ISO":
                    amt_exposure += allocated_shares * option_spread * profile.amt_rate

            cost_basis = grant.fair_market_value_at_vest or blended_fmv or grant.strike_price
            capital_gains += max(blended_price - cost_basis, 0.0) * allocated_shares

        total_income_tax_rate = (
            profile.marginal_income_tax_rate + profile.state_tax_rate
        )
        total_capital_gains_rate = (
            profile.long_term_capital_gains_rate + profile.state_tax_rate
        )

        income_tax = ordinary_income * total_income_tax_rate
        gains_tax = capital_gains * total_capital_gains_rate
        total_tax = income_tax + gains_tax + amt_exposure
        gross_proceeds = blended_price * shares
        net_proceeds = gross_proceeds - total_tax

        return TaxEstimate(
            ordinary_income=ordinary_income,
            capital_gains=capital_gains,
            amt_exposure=amt_exposure,
            total_tax=total_tax,
            net_proceeds=net_proceeds,
        )

    def _blended_price(self, grants: Iterable[EquityGrant]) -> float:
        grants = list(grants)
        total_shares = sum(grant.vested_shares for grant in grants) or 1
        return sum(grant.current_share_price * grant.vested_shares for grant in grants) / total_shares

    def _blended_strike(self, grants: Iterable[EquityGrant]) -> float:
        grants = list(grants)
        total_shares = sum(grant.vested_shares for grant in grants) or 1
        return sum(grant.strike_price * grant.vested_shares for grant in grants) / total_shares

    def _blended_fmv(self, grants: Iterable[EquityGrant]) -> float:
        grants = list(grants)
        total_shares = sum(grant.vested_shares for grant in grants) or 1
        return sum(grant.fair_market_value_at_vest * grant.vested_shares for grant in grants) / total_shares


tax_service = TaxService()
