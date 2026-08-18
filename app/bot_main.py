"""Entrypoint for running the Telegram bot in polling mode."""

import asyncio
import sys

from app.bot.factory import create_telegram_runtime
from app.config.logging import configure_logging, get_logger
from app.config.settings import get_settings
from app.core.container import Container

logger = get_logger(__name__)


async def main() -> None:
    settings = get_settings()
    configure_logging(settings)

    if not settings.telegram_bot_token:
        logger.error("telegram_token_missing", hint="set TELEGRAM_BOT_TOKEN in .env")
        sys.exit(1)

    async with Container(settings) as container:
        runtime = create_telegram_runtime(container)
        try:
            await runtime.start_polling()
        finally:
            await runtime.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("bot_interrupted")
