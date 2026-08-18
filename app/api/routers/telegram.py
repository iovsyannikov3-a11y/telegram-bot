"""Telegram webhook endpoint.

Active only when TELEGRAM_MODE=webhook; the update is verified by the secret
token and handed to the aiogram dispatcher.
"""

from typing import Any

from aiogram.types import Update
from fastapi import APIRouter, Header, Request, Response, status

from app.config.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["telegram"])


@router.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    payload: dict[str, Any],
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> Response:
    settings = request.app.state.container.settings
    if settings.telegram_webhook_secret and (
        x_telegram_bot_api_secret_token != settings.telegram_webhook_secret
    ):
        logger.warning("telegram_webhook_rejected")
        return Response(status_code=status.HTTP_401_UNAUTHORIZED)

    telegram = getattr(request.app.state, "telegram", None)
    if telegram is None:
        logger.warning("telegram_webhook_disabled")
        return Response(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)

    update = Update.model_validate(payload, context={"bot": telegram.bot})
    await telegram.dispatcher.feed_update(telegram.bot, update)
    return Response(status_code=status.HTTP_200_OK)
