from datetime import UTC, datetime
from typing import Any

import pytest
from aiogram.types import Chat, Message
from aiogram.types import User as TelegramUser

from app.bot.factory import create_dispatcher, create_telegram_runtime
from app.bot.handlers.start import handle_start
from app.bot.texts import START_GREETING
from app.config.settings import Settings
from app.core.container import Container

sent_messages: list[tuple[str, dict[str, Any]]] = []


class RecordingMessage(Message):
    """Message stub capturing the reply instead of calling the Telegram API."""

    async def answer(self, text: str, **kwargs: Any) -> "RecordingMessage":  # type: ignore[override]
        sent_messages.append((text, kwargs))
        return self


def make_message() -> RecordingMessage:
    return RecordingMessage(
        message_id=1,
        date=datetime.now(UTC),
        chat=Chat(id=42, type="private"),
        from_user=TelegramUser(id=42, is_bot=False, first_name="Ivan"),
        text="/start",
    )


@pytest.mark.asyncio
async def test_start_handler_greets_and_offers_button() -> None:
    sent_messages.clear()

    await handle_start(make_message())

    assert len(sent_messages) == 1
    text, kwargs = sent_messages[0]
    assert text == START_GREETING
    assert kwargs["reply_markup"] is not None


def test_telegram_runtime_initializes(settings: Settings) -> None:
    runtime = create_telegram_runtime(Container(settings))

    assert runtime.bot.id == 123456
    assert runtime.dispatcher.sub_routers


def test_dispatcher_registers_error_handler(settings: Settings) -> None:
    dispatcher = create_dispatcher(Container(settings))

    assert dispatcher.errors.handlers
