from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.config.settings import settings
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.utils.constants import UserRole


class RoleMiddleware(BaseMiddleware):
    """.env dagi ADMIN_IDS asosida foydalanuvchi rolini avtomatik ADMIN qilib qo'yadi."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("user")
        if user and user.telegram_id in settings.admin_ids and user.role != UserRole.ADMIN:
            uow: UnitOfWork = data["uow"]
            user = await uow.users.update(user, role=UserRole.ADMIN)
            data["user"] = user

        return await handler(event, data)
