from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.article import Article
from app.models.digest import Digest, DigestSection, DigestArticle
from app.models.job import Job
from app.models.persona import Persona
from app.models.source import Source
from app.services.ingestion.base import RawArticle
from app.services.ingestion.hn_ingester import HNIngester
from app.services.ingestion.reddit_ingester import RedditIngester
from app.services.ingestion.rss_ingester import RSSIngester
from app.services.ingestion.producthunt_ingester import ProductHuntIngester
from app.services.ingestion.indiehackers_ingester import IndieHackersIngester
from app.services.pipeline.pre_filter import PreFilter
from app.services.pipeline.llm_evaluator import LLMEvaluator
from app.services.pipeline.deduplicator import Deduplicator
from app.services.pipeline.clusterer import Clusterer
from app.services.pipeline.summarizer import Summarizer

from sqlalchemy import select

logger = get_logger(__name__)

INGESTER_MAP = {
    "hn": HNIngester,
    "reddit": RedditIngester,
    "rss": RSSIngester,
    "producthunt": ProductHuntIngester,
    "indiehackers": IndieHackersIngester,
}


class PipelineOrchestrator:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def run(self, persona: Persona, job: Job) -> Digest | None:
        try:
            job.status = "running"
            job.started_at = datetime.now(timezone.utc)
            job.steps_completed = []
            await self.db.flush()

            raw_articles = await self._ingest(persona)
            job.steps_completed.append("ingestion")
            await self.db.flush()

            if not raw_articles:
                logger.info("no_articles_ingested", persona=persona.slug)
                job.status = "completed"
                job.completed_at = datetime.now(timezone.utc)
                await self.db.flush()
                return None

            pre_filter = PreFilter(persona.slug, persona.config)
            filtered = pre_filter.filter(raw_articles)
            filtered_articles = [a for a, _ in filtered]
            job.steps_completed.append("pre_filter")
            await self.db.flush()

            evaluator = LLMEvaluator(persona.slug)
            evaluations = await evaluator.evaluate_batch(filtered_articles[:50])
            job.steps_completed.append("llm_evaluation")
            await self.db.flush()

            scored_articles = []
            for article, eval_result in zip(filtered_articles, evaluations):
                if eval_result.get("decision") == "include":
                    scored_articles.append((article, eval_result))

            dedup = Deduplicator()
            unique_articles = await dedup.deduplicate(
                [a for a, _ in scored_articles]
            )
            job.steps_completed.append("deduplication")
            await self.db.flush()

            clusterer = Clusterer()
            clusters = await clusterer.cluster(unique_articles)
            job.steps_completed.append("clustering")
            await self.db.flush()

            summarizer = Summarizer()
            sections_data = []
            for cluster_id, cluster_articles in clusters.items():
                topic = f"Topic {cluster_id + 1}"
                summary = await summarizer.summarize_cluster(topic, cluster_articles)
                sections_data.append((topic, summary, cluster_articles))
            job.steps_completed.append("summarization")
            await self.db.flush()

            digest = await self._build_digest(persona, sections_data, job)
            job.steps_completed.append("digest_build")
            job.status = "completed"
            job.completed_at = datetime.now(timezone.utc)
            await self.db.flush()

            logger.info(
                "pipeline_completed",
                persona=persona.slug,
                articles=len(unique_articles),
                sections=len(sections_data),
            )
            return digest

        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)
            job.completed_at = datetime.now(timezone.utc)
            await self.db.flush()
            logger.error("pipeline_failed", persona=persona.slug, error=str(e))
            raise

    async def _ingest(self, persona: Persona) -> list[RawArticle]:
        result = await self.db.execute(
            select(Source).where(Source.persona_id == persona.id, Source.is_active == True)
        )
        sources = result.scalars().all()

        all_articles: list[RawArticle] = []
        for source in sources:
            ingester_cls = INGESTER_MAP.get(source.source_type)
            if not ingester_cls:
                logger.warning("unknown_source_type", source_type=source.source_type)
                continue

            try:
                ingester = ingester_cls()
                articles = await ingester.fetch(source.config)
                all_articles.extend(articles)
                source.last_fetched_at = datetime.now(timezone.utc)
                source.health_status = "healthy"
            except Exception as e:
                source.health_status = "down"
                logger.warning("ingestion_failed", source=source.name, error=str(e))

        return all_articles

    async def _build_digest(
        self,
        persona: Persona,
        sections_data: list[tuple[str, str, list[RawArticle]]],
        job: Job,
    ) -> Digest:
        summarizer = Summarizer()
        topics = [s[0] for s in sections_data]
        title = await summarizer.generate_title(topics)

        total_articles = sum(len(s[2]) for s in sections_data)

        digest = Digest(
            persona_id=persona.id,
            job_id=job.id,
            title=title,
            article_count=total_articles,
            text_content=self._render_text(sections_data),
            html_content=self._render_html(title, sections_data),
        )
        self.db.add(digest)
        await self.db.flush()
        await self.db.refresh(digest)

        for idx, (topic, summary, articles) in enumerate(sections_data):
            section = DigestSection(
                digest_id=digest.id,
                cluster_label=topic,
                summary=summary,
                sort_order=idx,
            )
            self.db.add(section)

        await self.db.flush()
        return digest

    def _render_text(self, sections_data: list[tuple[str, str, list[RawArticle]]]) -> str:
        lines = []
        for topic, summary, articles in sections_data:
            lines.append(f"\n## {topic}")
            lines.append(summary)
            for a in articles[:5]:
                lines.append(f"  - {a.title} ({a.url})")
        return "\n".join(lines)

    def _render_html(
        self, title: str, sections_data: list[tuple[str, str, list[RawArticle]]]
    ) -> str:
        sections_html = ""
        for topic, summary, articles in sections_data:
            article_items = "".join(
                f'<li><a href="{a.url}">{a.title}</a></li>' for a in articles[:5]
            )
            sections_html += f"""
            <div class="section">
                <h2>{topic}</h2>
                <p>{summary}</p>
                <ul>{article_items}</ul>
            </div>"""

        return f"""<!DOCTYPE html>
<html>
<head><title>{title}</title>
<style>
body {{ font-family: -apple-system, sans-serif; max-width: 700px; margin: 0 auto; padding: 20px; }}
.section {{ margin-bottom: 24px; padding: 16px; border: 1px solid #e2e8f0; border-radius: 8px; }}
h1 {{ color: #1e293b; }} h2 {{ color: #3b82f6; }}
a {{ color: #2563eb; text-decoration: none; }}
ul {{ padding-left: 20px; }}
li {{ margin: 4px 0; }}
</style></head>
<body><h1>{title}</h1>{sections_html}</body></html>"""
