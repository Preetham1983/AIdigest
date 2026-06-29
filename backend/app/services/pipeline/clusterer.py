import numpy as np
from sklearn.cluster import KMeans

from app.services.llm.embedder import Embedder
from app.services.ingestion.base import RawArticle
from app.core.logging import get_logger

logger = get_logger(__name__)


class Clusterer:
    def __init__(self):
        self.embedder = Embedder()

    async def cluster(self, articles: list[RawArticle]) -> dict[int, list[RawArticle]]:
        if len(articles) <= 3:
            return {0: articles}

        texts = [f"{a.title} {(a.content or '')[:200]}" for a in articles]
        embeddings = await self.embedder.embed_batch(texts)
        matrix = np.array(embeddings)

        n_clusters = min(max(2, len(articles) // 3), 8)

        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(matrix)

        clusters: dict[int, list[RawArticle]] = {}
        for article, label in zip(articles, labels):
            cluster_id = int(label)
            if cluster_id not in clusters:
                clusters[cluster_id] = []
            clusters[cluster_id].append(article)

        logger.info(
            "clustering_complete",
            articles=len(articles),
            clusters=len(clusters),
        )
        return clusters
