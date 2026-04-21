import httpx
from app.core.config import settings
from typing import Dict, Any, List
from datetime import datetime, timedelta

class NewsService:
    def __init__(self):
        self.api_key = settings.NEWS_API_KEY
        self.base_url = "https://newsapi.org/v2"

    async def get_financial_news(self, query: str = "finance", days: int = 7) -> Dict[str, Any]:
        """Fetch financial news stories."""
        from_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        url = f"{self.base_url}/everything"
        params = {
            "q": query,
            "from": from_date,
            "sortBy": "relevancy",
            "pageSize": 10,
            "apiKey": self.api_key
        }
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()

    async def get_stock_news(self, symbol: str, days: int = 7) -> Dict[str, Any]:
        """Fetch news specific to a stock symbol."""
        return await self.get_financial_news(query=f"{symbol} stock", days=days)
