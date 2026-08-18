"""/start handler.

Handlers stay thin: they parse input, call services and render a reply.
User creation and onboarding logic arrive in Phase 2.
"""

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards import START_CALLBACK, start_keyboard
from app.bot.texts import ONBOARDING_NOT_READY, START_GREETING
from app.config.logging import get_logger

logger = get_logger(__name__)


async def handle_start(message: Message) -> None:
    logger.info("start_command", telegram_id=message.from_user.id if message.from_user else None)
    await message.answer(START_GREETING, reply_markup=start_keyboard())


async def handle_start_button(query: CallbackQuery) -> None:
    await query.answer()
    if isinstance(query.message, Message):
        await query.message.answer(ONBOARDING_NOT_READY)


def build_router() -> Router:
    router = Router(name="start")
    router.message.register(handle_start, CommandStart())
    router.callback_query.register(handle_start_button, F.data == START_CALLBACK)
    return router
