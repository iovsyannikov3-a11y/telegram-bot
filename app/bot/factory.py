"""aiogram Bot/Dispatcher construction and lifecycle."""

from __future__ import annotations

from dataclasses import dataclass

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.base import BaseStorage
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import RedisStorage

from app.bot.errors import register_error_handler
from app.bot.handlers import register_handlers
from app.bot.middlewares import register_middlewares
from app.config.logging import get_logger
from app.core.container import Container

logger = get_logger(__name__)


def create_bot(token: str) -> Bot:
    return Bot(token=token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))


def create_storage(container: Container) -> BaseStorage:
    try:
        return RedisStorage(redis=container.redis.client)
    except Exception as exc:  # pragma: no cover - defensive, Redis is optional for FSM
        logger.warning("fsm_redis_storage_unavailable", error=type(exc).__name__)
        return MemoryStorage()


def create_dispatcher(container: Container) -> Dispatcher:
    dispatcher = Dispatcher(storage=create_storage(container), container=container)
    register_middlewares(dispatcher, container)
    register_handlers(dispatcher)
    register_error_handler(dispatcher)
    return dispatcher


@dataclass(slots=True)
class TelegramRuntime:
    """Bundles the bot and dispatcher with their lifecycle operations."""

    bot: Bot
    dispatcher: Dispatcher
    container: Container

    async def setup_webhook(self) -> None:
        settings = self.container.settings
        url = f"{settings.telegram_webhook_url.rstrip('/')}{settings.telegram_webhook_path}"
        await self.bot.set_webhook(
            url=url,
            secret_token=settings.telegram_webhook_secret or None,
            drop_pending_updates=True,
        )

    async def start_polling(self) -> None:
        await self.bot.delete_webhook(drop_pending_updates=True)
        logger.info("bot_polling_started")
        await self.dispatcher.start_polling(self.bot)

    async def shutdown(self) -> None:
        await self.bot.session.close()
        logger.info("bot_stopped")


def create_telegram_runtime(container: Container) -> TelegramRuntime:
    token = container.settings.telegram_bot_token
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN is not configured")
    return TelegramRuntime(
        bot=create_bot(token),
        dispatcher=create_dispatcher(container),
        container=container,
    )
