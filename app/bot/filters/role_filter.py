from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from app.database.models.user import User
from app.utils.constants import UserRole


class IsAdmin(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery, user: User | None = None) -> bool:
        return bool(user and user.role == UserRole.ADMIN)


class IsModeratorOrAdmin(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery, user: User | None = None) -> bool:
        return bool(user and user.role in (UserRole.ADMIN, UserRole.MODERATOR))
