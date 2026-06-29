import os

import faiss
import numpy as np

from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class FAISSVectorStore:
    def __init__(self, dimension: int = 768):
        self.dimension = dimension
        self.index_path = os.path.join(settings.FAISS_INDEX_PATH, "vectors.index")
        self.id_map_path = os.path.join(settings.FAISS_INDEX_PATH, "id_map.npy")
        self.index: faiss.IndexFlatIP | None = None
        self.id_map: list[str] = []
        self._load_or_create()

    def _load_or_create(self) -> None:
        os.makedirs(settings.FAISS_INDEX_PATH, exist_ok=True)

        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
            if os.path.exists(self.id_map_path):
                self.id_map = list(np.load(self.id_map_path, allow_pickle=True))
            logger.info("faiss_index_loaded", vectors=self.index.ntotal)
        else:
            self.index = faiss.IndexFlatIP(self.dimension)
            self.id_map = []
            logger.info("faiss_index_created", dimension=self.dimension)

    def add(self, vector_id: str, vector: np.ndarray) -> None:
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        vector = vector.reshape(1, -1).astype(np.float32)
        self.index.add(vector)
        self.id_map.append(vector_id)

    def search(self, vector: np.ndarray, top_k: int = 5) -> list[tuple[str, float]]:
        if self.index.ntotal == 0:
            return []

        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        vector = vector.reshape(1, -1).astype(np.float32)

        scores, indices = self.index.search(vector, min(top_k, self.index.ntotal))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0 and idx < len(self.id_map):
                results.append((self.id_map[idx], float(score)))
        return results

    def is_duplicate(self, vector: np.ndarray, threshold: float | None = None) -> bool:
        if self.index.ntotal == 0:
            return False
        threshold = threshold or settings.FAISS_SIMILARITY_THRESHOLD
        results = self.search(vector, top_k=1)
        if results and results[0][1] >= threshold:
            return True
        return False

    def save(self) -> None:
        faiss.write_index(self.index, self.index_path)
        np.save(self.id_map_path, np.array(self.id_map, dtype=object))
        logger.info("faiss_index_saved", vectors=self.index.ntotal)

    @property
    def total_vectors(self) -> int:
        return self.index.ntotal if self.index else 0
