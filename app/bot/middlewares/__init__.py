from aiogram import Dispatcher

from app.bot.middlewares.logging import LoggingMiddleware
from app.bot.middlewares.rate_limit import RateLimitMiddleware
from app.core.container import Container


def register_middlewares(dispatcher: Dispatcher, container: Container) -> None:
    dispatcher.update.outer_middleware(LoggingMiddleware())
    dispatcher.update.outer_middleware(RateLimitMiddleware(container.redis))


__all__ = ["LoggingMiddleware", "RateLimitMiddleware", "register_middlewares"]
