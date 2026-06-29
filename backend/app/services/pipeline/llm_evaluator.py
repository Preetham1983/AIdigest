from app.services.llm.client import OllamaClient
from app.services.llm.prompts import GENAI_NEWS_EVALUATION, PRODUCT_IDEAS_EVALUATION
from app.services.ingestion.base import RawArticle
from app.core.logging import get_logger

logger = get_logger(__name__)


class LLMEvaluator:
    def __init__(self, persona_type: str):
        self.persona_type = persona_type
        self.client = OllamaClient()

    async def evaluate(self, article: RawArticle) -> dict:
        prompt_template = (
            GENAI_NEWS_EVALUATION if self.persona_type == "genai_news"
            else PRODUCT_IDEAS_EVALUATION
        )

        content = (article.content or "")[:500]
        prompt = prompt_template.format(title=article.title, content=content)

        try:
            result = await self.client.generate_json(prompt)
            return result
        except Exception as e:
            logger.warning("llm_evaluation_failed", article=article.title, error=str(e))
            return {"relevance_score": 0.0, "decision": "exclude"}

    async def evaluate_batch(self, articles: list[RawArticle]) -> list[dict]:
        results = []
        for article in articles:
            result = await self.evaluate(article)
            results.append(result)
        return results
