from __future__ import annotations

from datetime import date
from typing import List

from app.models.equity import AlertItem, EquityDashboard


class AlertService:
    def build_alerts(self, dashboard: EquityDashboard) -> List[AlertItem]:
        alerts: List[AlertItem] = []
        today = date.today()

        if dashboard.concentration_risk >= 70:
            alerts.append(
                AlertItem(
                    title="Concentration Risk",
                    message=(
                        "Your modeled equity exposure is heavily concentrated in one company. "
                        "Review partial sale or hedging scenarios."
                    ),
                    severity="high",
                )
            )

        for grant in dashboard.upcoming_vesting[:3]:
            alerts.append(
                AlertItem(
                    title="Upcoming Vesting",
                    message=(
                        f"{grant.grant_id} has shares vesting soon. Review tax withholding "
                        "and sale timing before the vest date."
                    ),
                    severity="medium",
                    due_date=grant.next_vesting_date,
                )
            )

        for grant in dashboard.grants:
            if grant.expiration_date:
                days_left = (grant.expiration_date - today).days
                if days_left <= 365:
                    alerts.append(
                        AlertItem(
                            title="Option Expiration",
                            message=(
                                f"{grant.grant_id} expires in {days_left} days. Confirm whether "
                                "to exercise, sell, or let it lapse."
                            ),
                            severity="high" if days_left <= 180 else "medium",
                            due_date=grant.expiration_date,
                        )
                    )

        if not alerts:
            alerts.append(
                AlertItem(
                    title="No Immediate Deadlines",
                    message="No urgent vesting or expiration events were identified in the current workspace.",
                    severity="low",
                )
            )

        return alerts


alert_service = AlertService()
