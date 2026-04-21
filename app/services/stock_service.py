import httpx
from app.core.config import settings
from typing import Dict, Any, List

class StockService:
    def __init__(self):
        self.api_key = settings.FINNHUB_API_KEY
        self.base_url = "https://finnhub.io/api/v1"

    async def get_quote(self, symbol: str) -> Dict[str, Any]:
        """Get real-time quote for a symbol."""
        url = f"{self.base_url}/quote"
        params = {"symbol": symbol, "token": self.api_key}
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()

    async def get_basic_financials(self, symbol: str) -> Dict[str, Any]:
        """Get basic financials for a symbol with formatted metrics."""
        url = f"{self.base_url}/stock/metric"
        params = {"symbol": symbol, "metric": "all", "token": self.api_key}
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            metrics = data.get("metric", {})
            return {
                "symbol": symbol.upper(),
                "pe_ratio": metrics.get("peBasicExclExtraTTM", "N/A"),
                "eps": metrics.get("epsExclExtraItemsTTM", "N/A"),
                "high_52w": metrics.get("52WeekHigh", "N/A"),
                "low_52w": metrics.get("52WeekLow", "N/A"),
                "market_cap": metrics.get("marketCapitalization", "N/A"),
                "div_yield": metrics.get("dividendYieldIndicatedAnnual", "N/A"),
                "margin_operating": metrics.get("operatingMarginTTM", "N/A"),
            }

    async def get_company_profile(self, symbol: str) -> Dict[str, Any]:
        """Get company profile with core business details."""
        url = f"{self.base_url}/stock/profile2"
        params = {"symbol": symbol, "token": self.api_key}
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            return {
                "name": data.get("name", "N/A"),
                "description": data.get("finnhubIndustry", "N/A"),
                "website": data.get("weburl", "N/A"),
                "exchange": data.get("exchange", "N/A"),
                "country": data.get("country", "N/A"),
                "currency": data.get("currency", "N/A"),
            }
