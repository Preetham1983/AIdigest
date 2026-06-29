from app.core.logging import setup_logging, get_logger
from app.dependencies import init_db

logger = get_logger(__name__)


async def on_startup() -> None:
    setup_logging()
    logger.info("application_starting")
    await init_db()
    logger.info("application_started")


async def on_shutdown() -> None:
    logger.info("application_shutting_down")
