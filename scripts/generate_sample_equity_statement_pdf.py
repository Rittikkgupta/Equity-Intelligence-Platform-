from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


OUTPUT_PATH = Path("data/sample_equity_statement_2026.pdf")


def build_pdf():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT_PATH),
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
        textColor=colors.HexColor("#122033"),
    )
    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#1F2937"),
    )

    story = [
        Paragraph("Northstar Electric Mobility, Inc. Equity Statement", title_style),
        Paragraph("Statement Date: 2026-04-20", body_style),
        Paragraph("Company: Northstar Electric Mobility, Inc.", body_style),
        Paragraph("Ticker: NSEM", body_style),
        Spacer(1, 10),
        Paragraph("Grant ID: NSEM-ISO-2023-01", body_style),
        Paragraph("Grant Type: ISO", body_style),
        Paragraph("Company: Northstar Electric Mobility, Inc.", body_style),
        Paragraph("Ticker: NSEM", body_style),
        Paragraph("Shares Granted: 12000", body_style),
        Paragraph("Vested Shares: 4800", body_style),
        Paragraph("Unvested Shares: 7200", body_style),
        Paragraph("Strike Price: $12.50", body_style),
        Paragraph("Current Share Price: $28.40", body_style),
        Paragraph("FMV at Vest: $22.10", body_style),
        Paragraph("Grant Date: 2023-03-15", body_style),
        Paragraph("Vesting Start Date: 2023-06-15", body_style),
        Paragraph("Next Vesting Date: 2026-06-15", body_style),
        Paragraph("Expiration Date: 2033-03-15", body_style),
        Paragraph("Notes: Executive incentive option grant with quarterly vesting.", body_style),
        Spacer(1, 12),
        Paragraph("Grant ID: NSEM-RSU-2024-02", body_style),
        Paragraph("Grant Type: RSU", body_style),
        Paragraph("Company: Northstar Electric Mobility, Inc.", body_style),
        Paragraph("Ticker: NSEM", body_style),
        Paragraph("Shares Granted: 6000", body_style),
        Paragraph("Vested Shares: 1500", body_style),
        Paragraph("Unvested Shares: 4500", body_style),
        Paragraph("Strike Price: $0.00", body_style),
        Paragraph("Current Share Price: $28.40", body_style),
        Paragraph("FMV at Vest: $24.75", body_style),
        Paragraph("Grant Date: 2024-02-01", body_style),
        Paragraph("Vesting Start Date: 2024-05-01", body_style),
        Paragraph("Next Vesting Date: 2026-05-01", body_style),
        Paragraph("Expiration Date: 2030-02-01", body_style),
        Paragraph("Notes: Retention RSU grant for leadership continuity.", body_style),
    ]

    doc.build(story)


if __name__ == "__main__":
    build_pdf()
    print(f"Created {OUTPUT_PATH}")
