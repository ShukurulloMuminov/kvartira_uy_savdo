from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.database.engine import async_session_factory
from app.database.uow import UnitOfWork


class DatabaseMiddleware(BaseMiddleware):
    """Har bir update uchun yangi AsyncSession va UnitOfWork yaratadi.

    Handler ichida `uow: UnitOfWork` argumenti sifatida avtomatik kiritiladi.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        async with async_session_factory() as session:
            uow = UnitOfWork(session)
            data["uow"] = uow
            data["session"] = session
            try:
                result = await handler(event, data)
            except Exception:
                await session.rollback()
                raise
            else:
                # Har update oxirida avtomatik commit — handler ichida repository
                # orqali qilingan barcha o'zgarishlar shu yerda saqlanadi.
                await session.commit()
                return result
