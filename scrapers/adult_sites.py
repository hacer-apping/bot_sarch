import asyncio
import aiohttp
import logging
import re
from typing import List, Dict
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

TIMEOUT = aiohttp.ClientTimeout(total=15)


class AdultSitesScraper:

    SITES = {
        "pornhub": {
            "name": "PornHub",
            "url": "https://www.pornhub.com/video/search?search={query}",
        },
        "xvideos": {
            "name": "XVideos",
            "url": "https://www.xvideos.com/?k={query}",
        },
        "xnxx": {
            "name": "XNXX",
            "url": "https://www.xnxx.com/search/{query}",
        },
        "xhamster": {
            "name": "XHAmster",
            "url": "https://xhamster.com/search/{query}",
        },
        "eporner": {
            "name": "ePorner",
            "url": "https://www.eporner.com/search/{query}/",
        },
        "redtube": {
            "name": "RedTube",
            "url": "https://www.redtube.com/?search={query}&search_in=titles_descriptions",
        },
        "avgle": {
            "name": "AVGLE",
            "url": "https://avgle.com/search/{query}",
        },
        "youjizz": {
            "name": "YouJizz",
            "url": "https://www.youjizz.com/movies/search/{query}/",
        },
        "txxx": {
            "name": "TXXX",
            "url": "https://txxx.com/search/{query}/",
        },
        "orgasm": {
            "name": "Orgasm",
            "url": "https://www.orgasm.com/search/{query}=",
        },
    }

    async def search_all(self, query: str) -> List[Dict]:
        tasks = []
        for site_key, site_info in self.SITES.items():
            task = self._search_site(site_key, query)
            tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)

        all_results = []
        for result in results:
            if isinstance(result, list):
                all_results.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Scraper error: {result}")

        return all_results

    async def _search_site(self, site_key: str, query: str) -> List[Dict]:
        site = self.SITES[site_key]
        url = site["url"].format(query=quote_plus(query))

        try:
            async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
                async with session.get(url, headers=HEADERS) as response:
                    if response.status != 200:
                        return []

                    html = await response.text()
                    soup = BeautifulSoup(html, "lxml")

                    parser_func = getattr(
                        self, f"_parse_{site_key}", self._parse_generic
                    )
                    results = parser_func(soup, site["name"])

                    return results

        except asyncio.TimeoutError:
            logger.warning(f"Timeout: {site_key}")
            return []
        except Exception as e:
            logger.error(f"Error {site_key}: {e}")
            return []

    def _parse_pornhub(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".phpVidContainer02, .porngifContainer, .videoUgcWrap")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".title-text, .filename")
                duration_el = video.select_one(".duration")
                views_el = video.select_one(".views")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"
                duration = duration_el.get_text(strip=True) if duration_el else ""
                views = views_el.get_text(strip=True) if views_el else ""

                if url and "/video" in url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                        "duration": duration,
                        "views": views,
                    })
            except Exception:
                continue

        return results

    def _parse_xvideos(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".videoMX12, .video-box, .video-frame__widget")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one("p, .name")
                duration_el = video.select_one(".durationBox, .duration")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"
                duration = duration_el.get_text(strip=True) if duration_el else ""

                if url and "xvideos.com/video" in url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                        "duration": duration,
                    })
            except Exception:
                continue

        return results

    def _parse_xnxx(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".thumb-block, .video-block, .mb-video-thumbnail")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".name, .title")
                duration_el = video.select_one(".duration")
                views_el = video.select_one(".views")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"
                duration = duration_el.get_text(strip=True) if duration_el else ""
                views = views_el.get_text(strip=True) if views_el else ""

                if url and "xnxx.com" in url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                        "duration": duration,
                        "views": views,
                    })
            except Exception:
                continue

        return results

    def _parse_xhamster(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select("[data-clip-id], .video-block, .poster")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".x-chunk-title, .title, h3")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"

                if url and "xhamster" in url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                    })
            except Exception:
                continue

        return results

    def _parse_eporner(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".video-item, .video-list-item, .eporner-video")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".title, .video-title")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"

                if url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                    })
            except Exception:
                continue

        return results

    def _parse_redtube(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".video-box, .video-list-item, .video-area")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".title")
                duration_el = video.select_one(".duration")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"
                duration = duration_el.get_text(strip=True) if duration_el else ""

                if url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                        "duration": duration,
                    })
            except Exception:
                continue

        return results

    def _parse_avgle(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".card, .video-card, .col-lg-3")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".card-title, .title")
                img_el = video.select_one("img")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"

                if url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                    })
            except Exception:
                continue

        return results

    def _parse_youjizz(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".video-item, .movie-item, .video-thumb")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".title")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"

                if url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                    })
            except Exception:
                continue

        return results

    def _parse_txxx(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".video-item, .video-block")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".title")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"

                if url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                    })
            except Exception:
                continue

        return results

    def _parse_orgasm(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []
        videos = soup.select(".video-item, .video-block")

        for video in videos[:10]:
            try:
                link_el = video.select_one("a")
                title_el = video.select_one(".title")

                if not link_el:
                    continue

                url = link_el.get("href", "")
                title = title_el.get_text(strip=True) if title_el else "بدون عنوان"

                if url:
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                    })
            except Exception:
                continue

        return results

    def _parse_generic(self, soup: BeautifulSoup, source: str) -> List[Dict]:
        results = []

        for link in soup.find_all("a", href=True)[:10]:
            try:
                url = link["href"]
                title = link.get_text(strip=True)

                if title and len(title) > 10 and url.startswith("http"):
                    results.append({
                        "title": title,
                        "url": url,
                        "source": source,
                    })
            except Exception:
                continue

        return results
