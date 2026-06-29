import httpx

from app.services.delivery.base import DeliveryResult
from app.core.logging import get_logger

logger = get_logger(__name__)

TELEGRAM_API = "https://api.telegram.org"
MAX_MESSAGE_LENGTH = 4096


class TelegramDelivery:
    def __init__(self, config: dict):
        self.bot_token = config.get("bot_token", "")
        self.chat_id = config.get("chat_id", "")

    async def send(self, content: str, html_content: str | None = None) -> DeliveryResult:
        if not self.bot_token or not self.chat_id:
            return DeliveryResult(False, "Telegram not configured", "telegram")

        try:
            chunks = self._split_message(content)
            async with httpx.AsyncClient(timeout=30.0) as client:
                for chunk in chunks:
                    resp = await client.post(
                        f"{TELEGRAM_API}/bot{self.bot_token}/sendMessage",
                        json={
                            "chat_id": self.chat_id,
                            "text": chunk,
                            "parse_mode": "Markdown",
                            "disable_web_page_preview": True,
                        },
                    )
                    resp.raise_for_status()

            logger.info("telegram_sent", chat_id=self.chat_id, chunks=len(chunks))
            return DeliveryResult(True, "Telegram message sent", "telegram")
        except Exception as e:
            logger.error("telegram_failed", error=str(e))
            return DeliveryResult(False, str(e), "telegram")

    async def test_connection(self) -> DeliveryResult:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"{TELEGRAM_API}/bot{self.bot_token}/getMe"
                )
                if resp.status_code == 200:
                    return DeliveryResult(True, "Bot connection successful", "telegram")
                return DeliveryResult(False, f"Status {resp.status_code}", "telegram")
        except Exception as e:
            return DeliveryResult(False, str(e), "telegram")

    def _split_message(self, text: str) -> list[str]:
        if len(text) <= MAX_MESSAGE_LENGTH:
            return [text]

        chunks = []
        while text:
            if len(text) <= MAX_MESSAGE_LENGTH:
                chunks.append(text)
                break
            split_at = text.rfind("\n", 0, MAX_MESSAGE_LENGTH)
            if split_at == -1:
                split_at = MAX_MESSAGE_LENGTH
            chunks.append(text[:split_at])
            text = text[split_at:].lstrip()
        return chunks
