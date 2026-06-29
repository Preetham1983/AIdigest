import time
from datetime import datetime, timezone

import httpx

from app.services.ingestion.base import AbstractIngester, RawArticle, SourceHealth

HN_API_BASE = "https://hn.algolia.com/api/v1"


class HNIngester:
    async def fetch(self, config: dict, hours: int = 24) -> list[RawArticle]:
        articles = []
        timestamp = int(time.time()) - (hours * 3600)

        async with httpx.AsyncClient(timeout=30.0) as client:
            params = {
                "tags": "story",
                "numericFilters": f"created_at_i>{timestamp}",
                "hitsPerPage": config.get("max_items", 100),
            }
            resp = await client.get(f"{HN_API_BASE}/search_by_date", params=params)
            resp.raise_for_status()
            data = resp.json()

            for hit in data.get("hits", []):
                articles.append(RawArticle(
                    external_id=str(hit["objectID"]),
                    title=hit.get("title", ""),
                    url=hit.get("url", f"https://news.ycombinator.com/item?id={hit['objectID']}"),
                    content=hit.get("story_text", ""),
                    author=hit.get("author", ""),
                    published_at=datetime.fromtimestamp(
                        hit.get("created_at_i", 0), tz=timezone.utc
                    ),
                    score=hit.get("points", 0),
                    comments=hit.get("num_comments", 0),
                ))

        return articles

    async def health_check(self, config: dict) -> SourceHealth:
        start = time.time()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"{HN_API_BASE}/search?query=test&hitsPerPage=1")
                latency = (time.time() - start) * 1000
                if resp.status_code == 200:
                    return SourceHealth("healthy", "OK", latency)
                return SourceHealth("degraded", f"Status {resp.status_code}", latency)
        except Exception as e:
            return SourceHealth("down", str(e))
