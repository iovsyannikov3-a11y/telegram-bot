"""Minimal dependency injection container.

Holds long-lived resources (settings, database, redis) and wires them into the
FastAPI application and the aiogram dispatcher. Application services are
registered here in later phases, so that neither Telegram handlers nor API
routers construct their own dependencies.
"""

from __future__ import annotations

from types import TracebackType

from app.config.logging import get_logger
from app.config.settings import Settings, get_settings
from app.infrastructure.database import Database
from app.infrastructure.redis import RedisClient

logger = get_logger(__name__)


class Container:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.database = Database(self.settings)
        self.redis = RedisClient(self.settings)

    async def startup(self) -> None:
        logger.info("container_startup", app_env=self.settings.app_env)

    async def shutdown(self) -> None:
        await self.database.dispose()
        await self.redis.close()
        logger.info("container_shutdown")

    async def __aenter__(self) -> Container:
        await self.startup()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.shutdown()
