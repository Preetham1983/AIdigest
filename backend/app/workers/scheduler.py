from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.core.logging import get_logger
from app.workers.tasks import run_daily_digest

logger = get_logger(__name__)

scheduler = AsyncIOScheduler()


def setup_scheduler() -> None:
    cron_parts = settings.DIGEST_SCHEDULE_CRON.split()
    if len(cron_parts) == 5:
        trigger = CronTrigger(
            minute=cron_parts[0],
            hour=cron_parts[1],
            day=cron_parts[2],
            month=cron_parts[3],
            day_of_week=cron_parts[4],
        )
    else:
        trigger = CronTrigger(hour=7, minute=0)

    scheduler.add_job(
        run_daily_digest,
        trigger=trigger,
        id="daily_digest",
        replace_existing=True,
        misfire_grace_time=3600,
    )

    scheduler.start()
    logger.info("scheduler_started", cron=settings.DIGEST_SCHEDULE_CRON)


def shutdown_scheduler() -> None:
    scheduler.shutdown(wait=False)
    logger.info("scheduler_stopped")
