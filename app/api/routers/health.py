"""Health check endpoints."""

from fastapi import APIRouter, Response, status

from app.api.dependencies import DatabaseDep, RedisDep, SettingsDep
from app.config.logging import get_logger
from app.schemas.health import HealthComponent, HealthResponse

logger = get_logger(__name__)

router = APIRouter(tags=["health"])

VERSION = "0.1.0"


@router.get("/health/live", response_model=HealthResponse)
async def liveness(settings: SettingsDep) -> HealthResponse:
    return HealthResponse(
        status="ok",
        app_env=str(settings.app_env),
        version=VERSION,
        components={},
    )


@router.get("/health/ready", response_model=HealthResponse)
async def readiness(
    settings: SettingsDep,
    database: DatabaseDep,
    redis: RedisDep,
    response: Response,
) -> HealthResponse:
    components: dict[str, HealthComponent] = {}

    try:
        await database.ping()
        components["postgres"] = HealthComponent(status="ok")
    except Exception as exc:
        logger.warning("healthcheck_postgres_failed", error=type(exc).__name__)
        components["postgres"] = HealthComponent(status="error", detail=type(exc).__name__)

    try:
        await redis.ping()
        components["redis"] = HealthComponent(status="ok")
    except Exception as exc:
        logger.warning("healthcheck_redis_failed", error=type(exc).__name__)
        components["redis"] = HealthComponent(status="error", detail=type(exc).__name__)

    overall = "ok" if all(c.status == "ok" for c in components.values()) else "error"
    if overall == "error":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthResponse(
        status=overall,
        app_env=str(settings.app_env),
        version=VERSION,
        components=components,
    )
