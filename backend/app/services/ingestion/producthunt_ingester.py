import time
from datetime import datetime, timezone

import httpx

from app.services.ingestion.base import RawArticle, SourceHealth

PH_API_URL = "https://api.producthunt.com/v2/api/graphql"


class ProductHuntIngester:
    async def fetch(self, config: dict, hours: int = 24) -> list[RawArticle]:
        articles = []
        token = config.get("api_token", "")
        if not token:
            return articles

        query = """
        query {
            posts(order: VOTES, first: 50) {
                edges {
                    node {
                        id
                        name
                        tagline
                        url
                        votesCount
                        commentsCount
                        createdAt
                        makers { name }
                    }
                }
            }
        }
        """

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(PH_API_URL, json={"query": query}, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        cutoff = time.time() - (hours * 3600)
        edges = data.get("data", {}).get("posts", {}).get("edges", [])

        for edge in edges:
            node = edge["node"]
            created = datetime.fromisoformat(node["createdAt"].replace("Z", "+00:00"))
            if created.timestamp() < cutoff:
                continue

            maker_names = ", ".join(m["name"] for m in node.get("makers", []))
            articles.append(RawArticle(
                external_id=str(node["id"]),
                title=node["name"],
                url=node["url"],
                content=node.get("tagline", ""),
                author=maker_names,
                published_at=created,
                score=node.get("votesCount", 0),
                comments=node.get("commentsCount", 0),
            ))

        return articles

    async def health_check(self, config: dict) -> SourceHealth:
        token = config.get("api_token", "")
        if not token:
            return SourceHealth("down", "No API token configured")

        start = time.time()
        try:
            headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    PH_API_URL,
                    json={"query": "{ viewer { id } }"},
                    headers=headers,
                )
                latency = (time.time() - start) * 1000
                if resp.status_code == 200:
                    return SourceHealth("healthy", "OK", latency)
                return SourceHealth("degraded", f"Status {resp.status_code}", latency)
        except Exception as e:
            return SourceHealth("down", str(e))
