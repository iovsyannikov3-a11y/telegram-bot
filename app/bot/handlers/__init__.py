from aiogram import Dispatcher

from app.bot.handlers import start


def register_handlers(dispatcher: Dispatcher) -> None:
    """Attach a fresh router tree so each dispatcher owns its own routers."""
    dispatcher.include_router(start.build_router())


__all__ = ["register_handlers"]
