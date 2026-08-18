"""Binds per-update logging context."""

from collections.abc import Awaitable, Callable
from typing import Any

import structlog
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update


class LoggingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        structlog.contextvars.clear_contextvars()
        if isinstance(event, Update):
            structlog.contextvars.bind_contextvars(update_id=event.update_id)
        user = data.get("event_from_user")
        if user is not None:
            structlog.contextvars.bind_contextvars(telegram_id=user.id)
        try:
            return await handler(event, data)
        finally:
            structlog.contextvars.clear_contextvars()
