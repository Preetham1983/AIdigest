import time
from datetime import datetime, timezone

import feedparser
import httpx

from app.services.ingestion.base import RawArticle, SourceHealth

IH_FEED_URL = "https://www.indiehackers.com/feed.xml"


class IndieHackersIngester:
    async def fetch(self, config: dict, hours: int = 24) -> list[RawArticle]:
        articles = []
        feed_url = config.get("feed_url", IH_FEED_URL)
        cutoff = time.time() - (hours * 3600)

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(feed_url)
            resp.raise_for_status()

        feed = feedparser.parse(resp.text)

        for entry in feed.entries[:config.get("max_items", 50)]:
            published = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
                if published.timestamp() < cutoff:
                    continue

            articles.append(RawArticle(
                external_id=entry.get("id", entry.get("link", "")),
                title=entry.get("title", ""),
                url=entry.get("link", ""),
                content=entry.get("summary", ""),
                author=entry.get("author", ""),
                published_at=published,
            ))

        return articles

    async def health_check(self, config: dict) -> SourceHealth:
        start = time.time()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(IH_FEED_URL)
                latency = (time.time() - start) * 1000
                if resp.status_code == 200:
                    return SourceHealth("healthy", "OK", latency)
                return SourceHealth("degraded", f"Status {resp.status_code}", latency)
        except Exception as e:
            return SourceHealth("down", str(e))
