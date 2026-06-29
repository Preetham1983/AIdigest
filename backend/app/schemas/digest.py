from pydantic import BaseModel
from datetime import datetime


class DigestSectionResponse(BaseModel):
    id: int
    cluster_label: str
    summary: str
    sort_order: int

    model_config = {"from_attributes": True}


class DigestResponse(BaseModel):
    id: int
    persona_id: int
    title: str
    generated_at: datetime
    article_count: int
    is_delivered: bool

    model_config = {"from_attributes": True}


class DigestDetailResponse(DigestResponse):
    html_content: str | None = None
    text_content: str | None = None
    sections: list[DigestSectionResponse] = []
