"""Simple per-user rate limiting backed by Redis.

Falls back to allowing the update when Redis is unavailable, so that the
critical path never depends on the cache (docs/DECISIONS.md D-19).
"""

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.config.logging import get_logger
from app.infrastructure.redis import RedisClient

logger = get_logger(__name__)


class RateLimitMiddleware(BaseMiddleware):
    def __init__(self, redis: RedisClient, limit: int = 20, window_seconds: int = 60) -> None:
        self._redis = redis
        self._limit = limit
        self._window_seconds = window_seconds

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        if user is None:
            return await handler(event, data)

        key = f"ratelimit:{user.id}"
        try:
            count = await self._redis.client.incr(key)
            if count == 1:
                await self._redis.client.expire(key, self._window_seconds)
        except Exception as exc:
            logger.warning("rate_limit_unavailable", error=type(exc).__name__)
            return await handler(event, data)

        if count > self._limit:
            logger.info("rate_limited", telegram_id=user.id)
            return None
        return await handler(event, data)
