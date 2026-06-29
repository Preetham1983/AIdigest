from app.services.llm.client import OllamaClient
from app.services.llm.prompts import SUMMARIZE_CLUSTER, GENERATE_DIGEST_TITLE
from app.services.ingestion.base import RawArticle
from app.core.logging import get_logger

logger = get_logger(__name__)


class Summarizer:
    def __init__(self):
        self.client = OllamaClient()

    async def summarize_cluster(self, topic: str, articles: list[RawArticle]) -> str:
        articles_text = "\n".join(
            f"- {a.title}: {(a.content or '')[:150]}" for a in articles[:10]
        )
        prompt = SUMMARIZE_CLUSTER.format(topic=topic, articles=articles_text)

        try:
            return await self.client.generate(prompt)
        except Exception as e:
            logger.warning("summarization_failed", topic=topic, error=str(e))
            return f"Collection of {len(articles)} articles about {topic}."

    async def generate_title(self, topics: list[str]) -> str:
        prompt = GENERATE_DIGEST_TITLE.format(topics=", ".join(topics[:5]))
        try:
            title = await self.client.generate(prompt)
            return title.strip()[:100]
        except Exception:
            return f"AI Digest - {len(topics)} Topics"
