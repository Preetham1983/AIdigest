from pydantic import BaseModel
from datetime import datetime


class PipelineRunRequest(BaseModel):
    persona_id: int | None = None


class JobResponse(BaseModel):
    id: int
    persona_id: int | None = None
    job_type: str
    status: str
    started_at: datetime | None = None
    completed_at: datetime | None = None
    error_message: str | None = None
    steps_completed: dict | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ScheduleResponse(BaseModel):
    cron: str
    next_run: str | None = None


class ScheduleUpdateRequest(BaseModel):
    cron: str
