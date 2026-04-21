from __future__ import annotations

from datetime import date

from app.models.equity import EquityDashboard, Recommendation


class RecommendationService:
    def generate(self, dashboard: EquityDashboard) -> Recommendation:
        if not dashboard.grants:
            return Recommendation(
                action="hold",
                priority_score=20,
                summary="Upload an equity statement or add grants to receive a recommendation.",
                rationale=["No holdings are currently available for analysis."],
            )

        today = date.today()
        soonest_expiry_days = min(
            (
                (grant.expiration_date - today).days
                for grant in dashboard.grants
                if grant.expiration_date
            ),
            default=9999,
        )

        top_exposure = max(dashboard.company_exposure.values(), default=0.0)
        upcoming_vesting_count = len(dashboard.upcoming_vesting)
        in_the_money_option_value = sum(
            grant.intrinsic_value for grant in dashboard.grants if grant.grant_type in {"ISO", "NSO"}
        )

        rationale = []
        action = "hold"
        priority = 45
        summary = "Your equity position looks manageable, with no immediate need to act."

        if top_exposure >= 70:
            action = "sell_now"
            priority = 88
            summary = "Concentration risk is high. A staged sale of vested shares should be prioritized."
            rationale.append(
                f"Company-stock exposure is concentrated at {top_exposure:.1f}% of modeled holdings value."
            )

        if soonest_expiry_days <= 365 and in_the_money_option_value > 0:
            action = "exercise_now"
            priority = max(priority, 92)
            summary = "You have in-the-money options nearing expiration, so exercising deserves priority."
            rationale.append(
                f"At least one option grant expires within {soonest_expiry_days} days."
            )

        if upcoming_vesting_count > 0 and action == "hold":
            action = "wait"
            priority = max(priority, 58)
            summary = "Near-term vesting events suggest waiting and reassessing after the next vest cycle."
            rationale.append(
                f"{upcoming_vesting_count} grant(s) have upcoming vesting dates in the next 120 days."
            )

        if not rationale:
            rationale.append(
                "Current concentration, vesting schedule, and time-to-expiry do not indicate a forced move."
            )

        return Recommendation(
            action=action,
            priority_score=priority,
            summary=summary,
            rationale=rationale,
        )


recommendation_service = RecommendationService()
