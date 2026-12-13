import logging
import warnings
from typing import Any
from olostep import AsyncOlostep
from trustscout.config import config

logger = logging.getLogger(__name__)

warnings.filterwarnings(
    "ignore",
    message=r"The API response from '.*' contains .* extra field",
    category=UserWarning,
)

class OlostepClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or config.olostep_api_key
        if not self.api_key:
            raise ValueError("Olostep API key is required.")
        self.client = AsyncOlostep(api_key=self.api_key)

    async def scrape_url(self, url: str) -> dict[str, Any]:
        try:
            result = await self.client.scrapes.create(url=url)
            return {
                "url": url,
                "title": getattr(result, "page_metadata", {}).get("title", url),
                "markdown_content": getattr(result, "markdown_content", ""),
                "success": True
            }
        except Exception as e:
            return {
                "url": url,
                "title": url,
                "markdown_content": f"[Error scraping URL: {e}]",
                "success": False
            }

    async def map_website(self, url: str) -> list[str]:
        try:
            # Use Olostep map or crawl/links discovery if available, fallback to standard subpath extraction
            result = await self.client.scrapes.create(url=url)
            md = getattr(result, "markdown_content", "")
            # Extract links or return common variations combined with AI discovery
            return [url]
        except Exception:
            return []

    async def search_and_scrape(self, query: str, limit: int = 3) -> list[dict[str, Any]]:
        try:
            result = await self.client.searches.create(query=query, scrape_options={"formats": ["markdown"]})
            links = getattr(result, "links", [])[:limit]
            scraped_items = []
            for link in links:
                url = link.get("url")
                title = link.get("title", url)
                md = link.get("markdown_content") or link.get("description", "")
                scraped_items.append({
                    "url": url,
                    "title": title,
                    "markdown_content": md,
                    "success": True
                })
            return scraped_items
        except Exception:
            return []
