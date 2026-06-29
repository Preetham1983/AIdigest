from sqlalchemy import select

from app.core.logging import get_logger
from app.dependencies import AsyncSessionLocal
from app.models.job import Job
from app.models.persona import Persona
from app.services.pipeline.orchestrator import PipelineOrchestrator

logger = get_logger(__name__)


async def run_daily_digest() -> None:
    logger.info("daily_digest_triggered")

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Persona).where(Persona.is_active == True)
        )
        personas = result.scalars().all()

        for persona in personas:
            try:
                job = Job(
                    persona_id=persona.id,
                    job_type="scheduled",
                    status="pending",
                )
                db.add(job)
                await db.flush()

                orchestrator = PipelineOrchestrator(db)
                await orchestrator.run(persona, job)
                await db.commit()

                logger.info("persona_digest_completed", persona=persona.slug)
            except Exception as e:
                await db.rollback()
                logger.error("persona_digest_failed", persona=persona.slug, error=str(e))
