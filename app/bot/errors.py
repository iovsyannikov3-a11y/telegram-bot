"""Global aiogram error handling."""

from aiogram import Dispatcher
from aiogram.types import ErrorEvent

from app.bot.texts import ERROR_GENERIC
from app.config.logging import get_logger
from app.core.exceptions import AppError

logger = get_logger(__name__)


async def handle_error(event: ErrorEvent) -> bool:
    message = event.update.message
    if isinstance(event.exception, AppError):
        logger.warning("bot_app_error", code=event.exception.code)
        text = event.exception.message
    else:
        logger.exception("bot_unhandled_error", error=type(event.exception).__name__)
        text = ERROR_GENERIC

    if message is not None:
        try:
            await message.answer(text)
        except Exception as exc:  # pragma: no cover - delivery failure must not loop
            logger.warning("bot_error_reply_failed", error=type(exc).__name__)
    return True


def register_error_handler(dispatcher: Dispatcher) -> None:
    dispatcher.errors.register(handle_error)
