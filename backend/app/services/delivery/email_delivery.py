from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.services.delivery.base import DeliveryResult
from app.core.logging import get_logger

logger = get_logger(__name__)


class EmailDelivery:
    def __init__(self, config: dict):
        self.host = config.get("smtp_host", "smtp.gmail.com")
        self.port = config.get("smtp_port", 587)
        self.user = config.get("smtp_user", "")
        self.password = config.get("smtp_password", "")
        self.from_address = config.get("from_address", self.user)
        self.to_address = config.get("to_address", "")

    async def send(self, content: str, html_content: str | None = None) -> DeliveryResult:
        if not all([self.host, self.user, self.password, self.to_address]):
            return DeliveryResult(False, "Email not configured", "email")

        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.from_address
            msg["To"] = self.to_address
            msg["Subject"] = "AI Intelligence Digest"

            msg.attach(MIMEText(content, "plain"))
            if html_content:
                msg.attach(MIMEText(html_content, "html"))

            await aiosmtplib.send(
                msg,
                hostname=self.host,
                port=self.port,
                username=self.user,
                password=self.password,
                start_tls=True,
            )

            logger.info("email_sent", to=self.to_address)
            return DeliveryResult(True, "Email sent", "email")
        except Exception as e:
            logger.error("email_failed", error=str(e))
            return DeliveryResult(False, str(e), "email")

    async def test_connection(self) -> DeliveryResult:
        try:
            smtp = aiosmtplib.SMTP(hostname=self.host, port=self.port)
            await smtp.connect()
            await smtp.starttls()
            await smtp.login(self.user, self.password)
            await smtp.quit()
            return DeliveryResult(True, "Connection successful", "email")
        except Exception as e:
            return DeliveryResult(False, str(e), "email")
