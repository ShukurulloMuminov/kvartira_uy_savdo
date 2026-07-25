from __future__ import annotations

import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

# Sodda in-memory throttling. Ko'p instansli production muhitda buni
# Redis asosidagi implementatsiya bilan almashtirish tavsiya etiladi
# (masalan redis SETNX + TTL orqali).
_last_call: dict[int, float] = {}

DEFAULT_COOLDOWN_SECONDS = 0.7


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, cooldown: float = DEFAULT_COOLDOWN_SECONDS) -> None:
        self.cooldown = cooldown

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user = data.get("event_from_user")
        if tg_user is None:
            return await handler(event, data)

        now = time.monotonic()
        last = _last_call.get(tg_user.id, 0.0)
        if now - last < self.cooldown:
            return None  # so'rovni sekinlashtirish — javob yubormaymiz
        _last_call[tg_user.id] = now

        return await handler(event, data)
