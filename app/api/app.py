"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.errors import register_exception_handlers
from app.api.routers import api_router
from app.bot.factory import TelegramRuntime, create_telegram_runtime
from app.config.logging import configure_logging, get_logger
from app.config.settings import Settings, TelegramMode, get_settings
from app.core.container import Container

logger = get_logger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        container = Container(settings)
        await container.startup()
        app.state.container = container
        telegram: TelegramRuntime | None = None

        if settings.telegram_mode is TelegramMode.WEBHOOK and settings.telegram_bot_token:
            telegram = create_telegram_runtime(container)
            app.state.telegram = telegram
            await telegram.setup_webhook()
            logger.info("telegram_webhook_ready", path=settings.telegram_webhook_path)

        logger.info("api_started", app_env=str(settings.app_env))
        try:
            yield
        finally:
            if telegram is not None:
                await telegram.shutdown()
            await container.shutdown()
            logger.info("api_stopped")

    app = FastAPI(
        title="Антикризисный помощник для должников",
        version="0.1.0",
        debug=settings.debug,
        lifespan=lifespan,
    )
    app.include_router(api_router)
    register_exception_handlers(app)
    return app
