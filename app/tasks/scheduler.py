"""Background job scheduler.

Concrete jobs (payment reminders, daily plan, subscription expiration) are
registered here in later phases; the scheduler itself is infrastructure and
carries no business logic.
"""

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config.logging import get_logger
from app.core.container import Container

logger = get_logger(__name__)


def create_scheduler(container: Container) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        heartbeat,
        trigger="interval",
        minutes=5,
        id="heartbeat",
        replace_existing=True,
    )
    logger.info("scheduler_configured", app_env=str(container.settings.app_env))
    return scheduler


async def heartbeat() -> None:
    logger.debug("scheduler_heartbeat")
