"""Redis connection wrapper.

Redis is used for FSM storage, rate limiting and caches. The critical write path
does not depend on Redis (see docs/DECISIONS.md D-19).
"""

from redis.asyncio import Redis, from_url

from app.config.settings import Settings


class RedisClient:
    def __init__(self, settings: Settings) -> None:
        self._client: Redis = from_url(settings.redis_url, decode_responses=True)

    @property
    def client(self) -> Redis:
        return self._client

    async def ping(self) -> bool:
        result: bool = await self._client.ping()
        return result

    async def close(self) -> None:
        await self._client.aclose()
