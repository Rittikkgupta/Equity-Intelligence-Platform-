from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from uuid import uuid4

from pypdf import PdfReader

from app.models.equity import EquityGrant, ParsedDocument


class DocumentExtractionError(RuntimeError):
    """Raised when a PDF could not be parsed into a usable document."""


class EquityDocumentService:
    def parse_pdf(self, file_path: str) -> ParsedDocument:
        path = Path(file_path)
        reader = PdfReader(str(path))
        text = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
        if not text:
            raise DocumentExtractionError("The PDF did not contain readable text.")

        extracted_grants = self._extract_grants(text)
        metrics = self._extract_metrics(text)
        company_name = self._search(text, r"(?:Company|Issuer|Employer):\s*(.+)")
        if not company_name:
            company_name = self._search(text, r"^([A-Z][A-Za-z0-9 ,.&'-]+(?:Inc\.|Corp\.|Corporation|Ltd\.|LLC))", flags=re.MULTILINE)
        ticker = self._search(text, r"(?:Ticker|Symbol):\s*([A-Z.\-]+)")

        document_type = "equity_statement" if extracted_grants else "financial_report"
        summary = self._build_summary(text, extracted_grants, metrics, company_name)

        return ParsedDocument(
            document_id=str(uuid4()),
            file_name=path.name,
            document_type=document_type,
            parsed_at=datetime.utcnow(),
            company_name=company_name,
            ticker=ticker,
            summary=summary,
            extracted_metrics=metrics,
            extracted_grants=extracted_grants,
            text_excerpt=text[:1200],
        )

    def _extract_grants(self, text: str) -> List[EquityGrant]:
        # Split by "Grant ID:" but keep the delimiter for parsing
        sections = re.split(r"(?=Grant ID:\s*)", text)
        grants: List[EquityGrant] = []
        for section in sections:
            if "Grant ID:" not in section:
                continue
            grant_id = self._search(section, r"Grant ID:\s*([A-Z0-9\-]+)")
            grant_type = self._search(section, r"Grant Type:\s*(RSU|ISO|NSO|ESPP)")
            company_name = self._search(section, r"Company:\s*([^\n]+)")
            current_price = self._search_float(section, r"(?:Current Share Price|Current Price):\s*\$?\s*([0-9,]+(?:\.[0-9]+)?)")
            granted_shares = self._search_float(section, r"(?:Granted Shares|Shares Granted):\s*([0-9,]+(?:\.[0-9]+)?)")
            vested_shares = self._search_float(section, r"Vested Shares:\s*([0-9,]+(?:\.[0-9]+)?)")
            unvested_shares = self._search_float(section, r"Unvested Shares:\s*([0-9,]+(?:\.[0-9]+)?)")

            if not all([grant_id, grant_type, company_name, current_price is not None, granted_shares is not None]):
                continue

            grants.append(
                EquityGrant(
                    grant_id=grant_id,
                    company_name=company_name,
                    ticker=self._search(section, r"Ticker:\s*([A-Z.\-]+)"),
                    grant_type=grant_type,
                    granted_shares=granted_shares,
                    vested_shares=vested_shares or 0.0,
                    unvested_shares=unvested_shares or max(granted_shares - (vested_shares or 0.0), 0.0),
                    strike_price=self._search_float(section, r"Strike Price:\s*\$?([0-9,]+(?:\.[0-9]+)?)") or 0.0,
                    current_share_price=current_price,
                    fair_market_value_at_vest=self._search_float(
                        section, r"(?:FMV at Vest|Fair Market Value at Vest):\s*\$?([0-9,]+(?:\.[0-9]+)?)"
                    ) or 0.0,
                    grant_date=self._search_date(section, r"Grant Date:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})"),
                    vesting_start_date=self._search_date(section, r"Vesting Start Date:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})"),
                    next_vesting_date=self._search_date(section, r"Next Vesting Date:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})"),
                    expiration_date=self._search_date(section, r"Expiration Date:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})"),
                    notes=self._search(section, r"Notes:\s*(.+)") or "",
                )
            )
        return grants

    def _extract_metrics(self, text: str) -> Dict[str, str]:
        patterns = {
            "revenue": r"revenue of \$([0-9,.]+ million|\$?[0-9,.]+M|\$?[0-9,.]+B)",
            "adjusted_ebitda_margin": r"Adjusted EBITDA margin(?: expanded)? to ([0-9.]+%)",
            "free_cash_flow_guidance": r"free cash flow (?:expectations|guidance) (?:to )?(?:a range of )?(\$[0-9.,]+ million to \$[0-9.,]+ million|\$[0-9.,]+M to \$[0-9.,]+M)",
            "liquidity": r"Liquidity (?:remained )?(?:solid )?at (\$[0-9.,]+ billion|\$[0-9.,]+B)",
        }
        metrics: Dict[str, str] = {}
        for key, pattern in patterns.items():
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                metrics[key] = match.group(1)
        return metrics

    def _build_summary(
        self,
        text: str,
        grants: List[EquityGrant],
        metrics: Dict[str, str],
        company_name: Optional[str],
    ) -> str:
        if grants:
            total_grants = len(grants)
            total_shares = sum(grant.granted_shares for grant in grants)
            vested_shares = sum(grant.vested_shares for grant in grants)
            return (
                f"Parsed {total_grants} equity grant(s) for {company_name or 'the uploaded company'}. "
                f"The document contains {total_shares:,.0f} granted shares, with {vested_shares:,.0f} currently vested."
            )

        if metrics:
            parts = [f"{key.replace('_', ' ')}: {value}" for key, value in metrics.items()]
            return (
                f"Parsed a financial report for {company_name or 'the uploaded issuer'}. "
                + "Key highlights include " + "; ".join(parts) + "."
            )

        first_lines = " ".join(text.splitlines()[:3]).strip()
        return (
            "Parsed the uploaded PDF and stored it for retrieval. "
            f"Document preview: {first_lines[:220]}"
        )

    def _search(self, text: str, pattern: str, flags: int = 0) -> Optional[str]:
        match = re.search(pattern, text, flags=flags)
        if match:
            return match.group(1).strip()
        return None

    def _search_float(self, text: str, pattern: str) -> Optional[float]:
        value = self._search(text, pattern)
        if value is None:
            return None
        clean_value = value.replace(",", "").lower().strip()
        
        # Handle M/B abbreviations
        multiplier = 1.0
        if clean_value.endswith("m"):
            multiplier = 1_000_000.0
            clean_value = clean_value[:-1].strip()
        elif clean_value.endswith("b"):
            multiplier = 1_000_000_000.0
            clean_value = clean_value[:-1].strip()
        elif "million" in clean_value:
            multiplier = 1_000_000.0
            clean_value = clean_value.replace("million", "").strip()
        elif "billion" in clean_value:
            multiplier = 1_000_000_000.0
            clean_value = clean_value.replace("billion", "").strip()

        try:
            return float(clean_value) * multiplier
        except ValueError:
            return None

    def _search_date(self, text: str, pattern: str):
        value = self._search(text, pattern)
        if not value:
            return None
        return datetime.strptime(value, "%Y-%m-%d").date()


equity_document_service = EquityDocumentService()
