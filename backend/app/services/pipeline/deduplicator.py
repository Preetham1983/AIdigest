from app.services.llm.embedder import Embedder
from app.services.vector_store.faiss_store import FAISSVectorStore
from app.services.ingestion.base import RawArticle
from app.core.logging import get_logger

logger = get_logger(__name__)


class Deduplicator:
    def __init__(self):
        self.embedder = Embedder()
        self.store = FAISSVectorStore()

    async def deduplicate(self, articles: list[RawArticle]) -> list[RawArticle]:
        unique_articles = []

        for article in articles:
            text = f"{article.title} {(article.content or '')[:200]}"
            embedding = await self.embedder.embed(text)

            if not self.store.is_duplicate(embedding):
                self.store.add(article.external_id, embedding)
                unique_articles.append(article)
            else:
                logger.debug("duplicate_detected", title=article.title)

        self.store.save()
        logger.info(
            "deduplication_complete",
            input=len(articles),
            output=len(unique_articles),
            removed=len(articles) - len(unique_articles),
        )
        return unique_articles
