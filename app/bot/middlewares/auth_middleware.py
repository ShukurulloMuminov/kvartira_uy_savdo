from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User as TgUser

from app.database.uow import UnitOfWork
from app.services.user_service import UserService


class AuthMiddleware(BaseMiddleware):
    """Har bir update kelganda foydalanuvchini DB'da topadi yoki yaratadi.

    Natijada handler'larga `user: User` argumenti avtomatik uzatiladi.
    DatabaseMiddleware'dan KEYIN ro'yxatga olinishi shart (uow kerak).
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user: TgUser | None = data.get("event_from_user")
        uow: UnitOfWork = data["uow"]

        if tg_user is not None:
            service = UserService(uow)
            user, _created = await service.get_or_register(
                telegram_id=tg_user.id,
                fullname=tg_user.full_name,
                username=tg_user.username,
            )
            data["user"] = user

        return await handler(event, data)
