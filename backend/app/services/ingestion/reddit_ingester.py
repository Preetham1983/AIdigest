import time
from datetime import datetime, timezone

import httpx

from app.services.ingestion.base import RawArticle, SourceHealth


class RedditIngester:
    async def fetch(self, config: dict, hours: int = 24) -> list[RawArticle]:
        articles = []
        subreddits = config.get("subreddits", ["MachineLearning"])
        limit = config.get("max_items", 50)
        cutoff = time.time() - (hours * 3600)

        headers = {"User-Agent": "AIDigestBot/1.0"}

        async with httpx.AsyncClient(timeout=30.0, headers=headers) as client:
            for sub in subreddits:
                try:
                    resp = await client.get(
                        f"https://www.reddit.com/r/{sub}/hot.json",
                        params={"limit": limit},
                    )
                    resp.raise_for_status()
                    data = resp.json()

                    for post in data.get("data", {}).get("children", []):
                        post_data = post["data"]
                        created = post_data.get("created_utc", 0)
                        if created < cutoff:
                            continue

                        articles.append(RawArticle(
                            external_id=post_data["id"],
                            title=post_data.get("title", ""),
                            url=post_data.get("url", ""),
                            content=post_data.get("selftext", ""),
                            author=post_data.get("author", ""),
                            published_at=datetime.fromtimestamp(created, tz=timezone.utc),
                            score=post_data.get("score", 0),
                            comments=post_data.get("num_comments", 0),
                        ))
                except Exception:
                    continue

        return articles

    async def health_check(self, config: dict) -> SourceHealth:
        start = time.time()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    "https://www.reddit.com/r/MachineLearning/hot.json?limit=1",
                    headers={"User-Agent": "AIDigestBot/1.0"},
                )
                latency = (time.time() - start) * 1000
                if resp.status_code == 200:
                    return SourceHealth("healthy", "OK", latency)
                return SourceHealth("degraded", f"Status {resp.status_code}", latency)
        except Exception as e:
            return SourceHealth("down", str(e))
