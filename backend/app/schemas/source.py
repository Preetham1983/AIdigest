from pydantic import BaseModel
from datetime import datetime


class SourceBase(BaseModel):
    persona_id: int
    name: str
    source_type: str
    url: str | None = None
    config: dict = {}
    is_active: bool = True


class SourceCreate(SourceBase):
    pass


class SourceUpdate(BaseModel):
    name: str | None = None
    url: str | None = None
    config: dict | None = None
    is_active: bool | None = None


class SourceResponse(SourceBase):
    id: int
    last_fetched_at: datetime | None = None
    health_status: str = "unknown"
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
