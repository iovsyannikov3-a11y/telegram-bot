"""API-level error handling."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.config.logging import get_logger
from app.core.exceptions import (
    AccessDeniedError,
    AppError,
    ExternalServiceError,
    LimitExceededError,
    NotFoundError,
    ValidationError,
)

logger = get_logger(__name__)

_STATUS_BY_ERROR: dict[type[AppError], int] = {
    ValidationError: 422,
    NotFoundError: status.HTTP_404_NOT_FOUND,
    AccessDeniedError: status.HTTP_403_FORBIDDEN,
    LimitExceededError: status.HTTP_429_TOO_MANY_REQUESTS,
    ExternalServiceError: status.HTTP_502_BAD_GATEWAY,
}


def _status_for(error: AppError) -> int:
    for error_type, http_status in _STATUS_BY_ERROR.items():
        if isinstance(error, error_type):
            return http_status
    return status.HTTP_500_INTERNAL_SERVER_ERROR


async def app_error_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, AppError):
        return await unhandled_error_handler(request, exc)
    http_status = _status_for(exc)
    logger.warning("app_error", code=exc.code, path=request.url.path, status=http_status)
    return JSONResponse(
        status_code=http_status, content={"error": exc.code, "message": exc.message}
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled_error", path=request.url.path, error=type(exc).__name__)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "internal_error", "message": "Внутренняя ошибка приложения."},
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)
