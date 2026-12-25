import asyncio
import logging
from typing import List, Dict
from scrapers.adult_sites import AdultSitesScraper

logger = logging.getLogger(__name__)


class SearchEngine:
    def __init__(self):
        self.adult_scraper = AdultSitesScraper()

    async def search(self, query: str) -> List[Dict]:
        results = await self.adult_scraper.search_all(query)
        results = self._deduplicate(results)
        results = self._sort_results(results)
        return results

    def _deduplicate(self, results: List[Dict]) -> List[Dict]:
        seen_urls = set()
        unique = []
        for r in results:
            url = r.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique.append(r)
        return unique

    def _sort_results(self, results: List[Dict]) -> List[Dict]:
        priority = {
            'PornHub': 1,
            'XVideos': 2,
            'XNXX': 3,
            'XHAmster': 4,
            'AVGLE': 5,
        }
        results.sort(key=lambda x: priority.get(x.get("source", ""), 99))
        return results