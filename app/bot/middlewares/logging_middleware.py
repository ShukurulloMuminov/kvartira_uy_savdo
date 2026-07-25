from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

logger = logging.getLogger("bot.updates")


class LoggingMiddleware(BaseMiddleware):
    """Har bir update'ni strukturaviy tarzda logga yozadi (audit/debug uchun)."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user = data.get("event_from_user")
        user_id = tg_user.id if tg_user else "unknown"

        if isinstance(event, Message):
            logger.info("Message from %s: %s", user_id, (event.text or event.content_type))
        elif isinstance(event, CallbackQuery):
            logger.info("Callback from %s: %s", user_id, event.data)

        try:
            return await handler(event, data)
        except Exception:
            logger.exception("Handlerda xatolik yuz berdi (user=%s)", user_id)
            raise
