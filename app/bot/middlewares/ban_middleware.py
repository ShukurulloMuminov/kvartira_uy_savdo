from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from app.database.models.user import User


class BanMiddleware(BaseMiddleware):
    """Bloklangan foydalanuvchilarni har qanday harakatdan to'xtatadi."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("user")
        if user and user.is_banned:
            if isinstance(event, Message):
                await event.answer("🚫 Siz ushbu botdan foydalanishdan bloklangansiz.")
            elif isinstance(event, CallbackQuery):
                await event.answer("🚫 Siz bloklangansiz.", show_alert=True)
            return None

        return await handler(event, data)
