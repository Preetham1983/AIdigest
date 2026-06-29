from datetime import datetime, timezone

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from app.core.auth import get_current_user
from app.core.exceptions import NotFoundError
from app.dependencies import DbSession
from app.models.job import Job
from app.schemas.pipeline import PipelineRunRequest, JobResponse, ScheduleResponse, ScheduleUpdateRequest
from app.config import settings

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.post("/run", response_model=JobResponse, status_code=201)
async def trigger_pipeline(body: PipelineRunRequest, db: DbSession):
    job = Job(
        persona_id=body.persona_id,
        job_type="full_pipeline",
        status="pending",
        created_at=datetime.now(timezone.utc),
    )
    db.add(job)
    await db.flush()
    await db.refresh(job)

    # Pipeline execution will be handled by the worker/scheduler
    job.status = "running"
    job.started_at = datetime.now(timezone.utc)
    await db.flush()

    return job


@router.get("/jobs", response_model=list[JobResponse])
async def list_jobs(db: DbSession):
    result = await db.execute(select(Job).order_by(Job.created_at.desc()).limit(50))
    return result.scalars().all()


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: int, db: DbSession):
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise NotFoundError("Job", job_id)
    return job


@router.delete("/jobs/{job_id}", status_code=204)
async def cancel_job(job_id: int, db: DbSession):
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise NotFoundError("Job", job_id)
    if job.status == "running":
        job.status = "cancelled"
        job.completed_at = datetime.now(timezone.utc)


@router.get("/schedule", response_model=ScheduleResponse)
async def get_schedule():
    return ScheduleResponse(cron=settings.DIGEST_SCHEDULE_CRON)


@router.put("/schedule", response_model=ScheduleResponse)
async def update_schedule(body: ScheduleUpdateRequest):
    settings.DIGEST_SCHEDULE_CRON = body.cron
    return ScheduleResponse(cron=body.cron)
