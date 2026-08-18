"""Entrypoint for the background job worker (APScheduler, see DECISIONS D-01)."""

import asyncio

from app.config.logging import configure_logging, get_logger
from app.config.settings import get_settings
from app.core.container import Container
from app.tasks.scheduler import create_scheduler

logger = get_logger(__name__)


async def main() -> None:
    settings = get_settings()
    configure_logging(settings)

    async with Container(settings) as container:
        scheduler = create_scheduler(container)
        scheduler.start()
        logger.info("worker_started")
        try:
            await asyncio.Event().wait()
        finally:
            scheduler.shutdown(wait=False)
            logger.info("worker_stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("worker_interrupted")
