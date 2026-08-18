"""Shared inline keyboards."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.texts import START_BUTTON

START_CALLBACK = "onboarding:start"


def start_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=START_BUTTON, callback_data=START_CALLBACK)],
        ]
    )
