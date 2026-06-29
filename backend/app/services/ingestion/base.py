from typing import Protocol, runtime_checkable
from dataclasses import dataclass
from datetime import datetime


@dataclass
class RawArticle:
    external_id: str
    title: str
    url: str
    content: str | None = None
    author: str | None = None
    published_at: datetime | None = None
    score: int = 0
    comments: int = 0


@dataclass
class SourceHealth:
    status: str
    message: str
    latency_ms: float | None = None


@runtime_checkable
class AbstractIngester(Protocol):
    async def fetch(self, config: dict, hours: int = 24) -> list[RawArticle]: ...
    async def health_check(self, config: dict) -> SourceHealth: ...
