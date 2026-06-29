import re

from app.services.ingestion.base import RawArticle


GENAI_KEYWORDS = [
    "ai", "llm", "gpt", "transformer", "neural", "machine learning", "deep learning",
    "langchain", "openai", "anthropic", "ollama", "huggingface", "fine-tuning", "rag",
    "embedding", "vector", "agent", "multimodal", "diffusion", "pytorch", "tensorflow",
    "mlops", "inference", "quantization", "lora", "mistral", "llama", "claude",
]

PRODUCT_KEYWORDS = [
    "launch", "built", "shipped", "mvp", "saas", "side project", "indie",
    "revenue", "mrr", "customers", "startup", "bootstrapped", "product hunt",
    "maker", "no-code", "api", "tool", "platform",
]


class PreFilter:
    def __init__(self, persona_type: str, config: dict | None = None):
        self.persona_type = persona_type
        self.config = config or {}
        self.keywords = self._get_keywords()
        self.min_score = self.config.get("min_engagement", 0)

    def _get_keywords(self) -> list[str]:
        custom = self.config.get("keywords", [])
        if custom:
            return custom
        if self.persona_type == "genai_news":
            return GENAI_KEYWORDS
        return PRODUCT_KEYWORDS

    def filter(self, articles: list[RawArticle]) -> list[tuple[RawArticle, float]]:
        results = []
        for article in articles:
            score = self._score(article)
            if score > 0:
                results.append((article, score))
        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def _score(self, article: RawArticle) -> float:
        text = f"{article.title} {article.content or ''}".lower()
        keyword_hits = sum(1 for kw in self.keywords if kw in text)

        if keyword_hits == 0:
            return 0.0

        keyword_score = min(keyword_hits / 3, 1.0) * 0.6

        engagement_score = 0.0
        if article.score > 100:
            engagement_score = 0.3
        elif article.score > 50:
            engagement_score = 0.2
        elif article.score > 10:
            engagement_score = 0.1

        length_score = 0.1 if len(text) > 200 else 0.0

        return keyword_score + engagement_score + length_score
