from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


OUTPUT_PATH = Path("data/sample_financial_report_q1_2026.pdf")


def currency(value):
    return f"${value:,.1f}M"


def percentage(value):
    return f"{value:.1f}%"


def build_pdf():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(OUTPUT_PATH),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=24,
            textColor=colors.HexColor("#0F172A"),
            alignment=TA_LEFT,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="ReportSubtitle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#475569"),
            spaceAfter=14,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SectionHeader",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=14,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=6,
            spaceBefore=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodySmall",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#1F2937"),
            spaceAfter=7,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CenterNote",
            parent=styles["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=8,
            leading=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#64748B"),
            spaceBefore=8,
        )
    )

    story = []

    story.append(Paragraph("Northstar Electric Mobility, Inc.", styles["ReportTitle"]))
    story.append(
        Paragraph(
            "Q1 FY2026 Investor Update | Sample Market-Style Financial Report for RAG Testing",
            styles["ReportSubtitle"],
        )
    )

    overview_table = Table(
        [
            ["Ticker", "NSEM"],
            ["Exchange", "NASDAQ"],
            ["Report Date", "April 15, 2026"],
            ["Analyst View", "Constructive with margin expansion and stable liquidity"],
        ],
        colWidths=[36 * mm, 110 * mm],
    )
    overview_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("LEADING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(overview_table)

    story.append(Spacer(1, 8))
    story.append(Paragraph("Executive Summary", styles["SectionHeader"]))
    story.append(
        Paragraph(
            "Northstar Electric Mobility reported first-quarter FY2026 revenue of "
            "$842.6 million, up 18.4% year over year, supported by higher fleet deliveries, "
            "improved battery-pack utilization, and disciplined pricing across its mid-market "
            "commercial van lineup. Adjusted EBITDA margin expanded to 14.2%, versus 10.8% in "
            "the prior-year period, reflecting manufacturing throughput gains and lower inbound "
            "logistics costs.",
            styles["BodySmall"],
        )
    )
    story.append(
        Paragraph(
            "Management reiterated full-year revenue guidance of $3.45 billion to $3.65 billion "
            "and raised free cash flow expectations to a range of $210 million to $250 million. "
            "Liquidity remained solid at $1.18 billion, including cash and undrawn revolving "
            "credit capacity. Net debt to adjusted EBITDA improved to 1.6x from 2.1x last quarter.",
            styles["BodySmall"],
        )
    )

    story.append(Paragraph("Key Financial Metrics", styles["SectionHeader"]))
    metrics = [
        ["Metric", "Q1 FY2026", "Q1 FY2025", "YoY Change"],
        ["Revenue", currency(842.6), currency(711.8), "+18.4%"],
        ["Gross Profit", currency(238.9), currency(176.4), "+35.4%"],
        ["Gross Margin", percentage(28.4), percentage(24.8), "+360 bps"],
        ["Adjusted EBITDA", currency(119.7), currency(76.9), "+55.7%"],
        ["Adjusted EBITDA Margin", percentage(14.2), percentage(10.8), "+340 bps"],
        ["Operating Cash Flow", currency(94.3), currency(41.7), "+126.1%"],
        ["Capital Expenditure", currency(38.6), currency(44.9), "-14.0%"],
        ["Free Cash Flow", currency(55.7), currency(-3.2), "nm"],
        ["Diluted EPS", "$0.42", "$0.19", "+121.1%"],
    ]
    metrics_table = Table(metrics, colWidths=[54 * mm, 34 * mm, 34 * mm, 34 * mm])
    metrics_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(metrics_table)

    story.append(Paragraph("Segment Performance", styles["SectionHeader"]))
    segment_table = Table(
        [
            ["Segment", "Revenue", "Growth", "Commentary"],
            [
                "Commercial Vans",
                currency(421.3),
                "+22.7%",
                "Fleet replacement demand remained firm across urban delivery operators.",
            ],
            [
                "Battery Systems",
                currency(233.8),
                "+16.2%",
                "Higher energy-density pack sales supported average selling price gains.",
            ],
            [
                "Charging Infrastructure",
                currency(112.4),
                "+9.8%",
                "Enterprise depot rollouts improved, though municipal projects remained slow.",
            ],
            [
                "Software and Services",
                currency(75.1),
                "+28.1%",
                "Subscription attach rates increased to 61% of new vehicle deliveries.",
            ],
        ],
        colWidths=[34 * mm, 26 * mm, 22 * mm, 86 * mm],
    )
    segment_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(segment_table)

    story.append(Paragraph("Management Commentary", styles["SectionHeader"]))
    story.append(
        Paragraph(
            "Chief Executive Officer Elena Marquez stated that the company entered FY2026 with "
            "healthy order visibility, improving unit economics, and a more balanced product mix. "
            "Management cited battery material cost stability and improved plant utilization as the "
            "main drivers of margin expansion. The company expects second-half revenue weighting to "
            "remain elevated as enterprise charging deployments and software renewals accelerate.",
            styles["BodySmall"],
        )
    )
    story.append(
        Paragraph(
            "Chief Financial Officer Daniel Cho highlighted that inventory days improved to 41 from "
            "49 in the prior quarter and that receivables quality remained stable. The company plans "
            "to prioritize operating cash conversion, limit discretionary capital expenditure, and "
            "retain flexibility for selective partnerships in energy storage and fleet analytics.",
            styles["BodySmall"],
        )
    )

    story.append(Paragraph("Forward Guidance", styles["SectionHeader"]))
    guidance_table = Table(
        [
            ["Guidance Item", "FY2026 Outlook"],
            ["Revenue", "$3.45B to $3.65B"],
            ["Adjusted EBITDA Margin", "13.5% to 14.5%"],
            ["Free Cash Flow", "$210M to $250M"],
            ["Capital Expenditure", "$170M to $190M"],
            ["Software Subscription Growth", "Above 25%"],
        ],
        colWidths=[58 * mm, 90 * mm],
    )
    guidance_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F766E")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0FDFA")]),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#99F6E4")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCFBF1")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(guidance_table)

    story.append(Paragraph("Risks to Monitor", styles["SectionHeader"]))
    story.append(
        Paragraph(
            "Key monitoring items include battery commodity volatility, slower public-sector charging "
            "approvals, customer concentration within last-mile delivery fleets, and execution risk "
            "around software cross-sell targets. A sustained drop in utilization at the Ohio assembly "
            "facility would pressure gross margin and delay free cash flow conversion.",
            styles["BodySmall"],
        )
    )

    story.append(Paragraph("Appendix: Sample Questions for RAG", styles["SectionHeader"]))
    story.append(
        Paragraph(
            "What was Northstar Electric Mobility's Q1 FY2026 revenue? What guidance did management "
            "provide for free cash flow? Which business segment grew the fastest year over year? "
            "What did the CFO say about inventory days and capital allocation priorities?",
            styles["BodySmall"],
        )
    )
    story.append(
        Paragraph(
            "This document is fictional and intended only for testing retrieval and question-answering pipelines.",
            styles["CenterNote"],
        )
    )

    doc.build(story)


if __name__ == "__main__":
    build_pdf()
    print(f"Created {OUTPUT_PATH}")
