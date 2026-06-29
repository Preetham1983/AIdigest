from pydantic import BaseModel
from datetime import datetime


class PersonaBase(BaseModel):
    name: str
    slug: str
    description: str | None = None
    config: dict = {}
    is_active: bool = True


class PersonaCreate(PersonaBase):
    pass


class PersonaUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    config: dict | None = None
    is_active: bool | None = None


class PersonaResponse(PersonaBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
