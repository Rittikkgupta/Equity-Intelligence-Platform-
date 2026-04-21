from __future__ import annotations

from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.equity import EquityDashboard, Recommendation, ScenarioComparison
from app.services.equity_service import equity_workspace_service


class ReportService:
    def generate_workspace_report(self, user_id: str, report_name: str) -> Path:
        dashboard = equity_workspace_service.build_dashboard(user_id)
        recommendation = equity_workspace_service.get_recommendation(user_id)
        scenario = equity_workspace_service.compare_scenario(
            user_id,
            scenario_name="base_case_sell_now",
        )

        report_dir = Path("data/generated_reports")
        report_dir.mkdir(parents=True, exist_ok=True)
        report_path = report_dir / f"{report_name}_{user_id}.pdf"
        self._build_pdf(report_path, dashboard, recommendation, scenario)
        return report_path

    def _build_pdf(
        self,
        report_path: Path,
        dashboard: EquityDashboard,
        recommendation: Recommendation,
        scenario: ScenarioComparison,
    ) -> None:
        doc = SimpleDocTemplate(
            str(report_path),
            pagesize=A4,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm,
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "TitleStyle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=18,
            textColor=colors.HexColor("#112031"),
        )
        section_style = ParagraphStyle(
            "SectionStyle",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            textColor=colors.HexColor("#112031"),
        )
        body_style = ParagraphStyle(
            "BodyStyle",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
        )

        story = [
            Paragraph("Equity Intelligence Strategy Report", title_style),
            Paragraph(
                f"Generated for {dashboard.user_id} on {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
                body_style,
            ),
            Spacer(1, 8),
            Paragraph("Portfolio Snapshot", section_style),
        ]

        summary_table = Table(
            [
                ["Total Holdings Value", f"${dashboard.total_holdings_value:,.0f}"],
                ["Vested Value", f"${dashboard.vested_value:,.0f}"],
                ["Unvested Value", f"${dashboard.unvested_value:,.0f}"],
                ["Exercisable Option Value", f"${dashboard.exercisable_value:,.0f}"],
                ["Concentration Risk", f"{dashboard.concentration_risk:.1f}%"],
            ],
            colWidths=[65 * mm, 75 * mm],
        )
        summary_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.extend([summary_table, Spacer(1, 8)])

        story.append(Paragraph("Recommendation", section_style))
        story.append(
            Paragraph(
                f"Action: {recommendation.action.replace('_', ' ').title()} | "
                f"Priority Score: {recommendation.priority_score}/100",
                body_style,
            )
        )
        story.append(Paragraph(recommendation.summary, body_style))
        for reason in recommendation.rationale:
            story.append(Paragraph(f"- {reason}", body_style))

        story.append(Spacer(1, 8))
        story.append(Paragraph("Scenario View", section_style))
        story.append(
            Paragraph(
                f"{scenario.narrative} Estimated tax: ${scenario.estimated_tax:,.0f}.",
                body_style,
            )
        )

        story.append(Spacer(1, 8))
        story.append(Paragraph("Alerts", section_style))
        for alert in dashboard.alerts:
            story.append(
                Paragraph(
                    f"{alert.title}: {alert.message}",
                    body_style,
                )
            )

        doc.build(story)


report_service = ReportService()
