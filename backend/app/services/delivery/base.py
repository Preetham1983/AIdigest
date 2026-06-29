from typing import Protocol, runtime_checkable
from dataclasses import dataclass


@dataclass
class DeliveryResult:
    success: bool
    message: str
    channel_type: str


@runtime_checkable
class AbstractDelivery(Protocol):
    async def send(self, content: str, html_content: str | None = None) -> DeliveryResult: ...
    async def test_connection(self) -> DeliveryResult: ...
