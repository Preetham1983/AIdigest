import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import feedparser
import httpx

from app.services.ingestion.base import RawArticle, SourceHealth


class RSSIngester:
    async def fetch(self, config: dict, hours: int = 24) -> list[RawArticle]:
        articles = []
        feed_url = config.get("feed_url", "")
        cutoff = time.time() - (hours * 3600)

        if not feed_url:
            return articles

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
        feed_url = config.get("feed_url", "")
        if not feed_url:
            return SourceHealth("down", "No feed URL configured")

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(feed_url)
                latency = (time.time() - start) * 1000
                if resp.status_code == 200:
                    return SourceHealth("healthy", "OK", latency)
                return SourceHealth("degraded", f"Status {resp.status_code}", latency)
        except Exception as e:
            return SourceHealth("down", str(e))
