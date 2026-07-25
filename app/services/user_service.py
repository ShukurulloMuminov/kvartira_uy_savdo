from __future__ import annotations

from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.utils.constants import UserRole
from app.utils.validators import is_valid_phone, normalize_phone


class UserService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def get_or_register(
        self, telegram_id: int, fullname: str, username: str | None
    ) -> tuple[User, bool]:
        """Foydalanuvchini bazadan topadi yoki avtomatik ro'yxatdan o'tkazadi."""
        return await self.uow.users.get_or_create(telegram_id, fullname, username)

    async def set_phone(self, user: User, raw_phone: str) -> bool:
        if not is_valid_phone(raw_phone):
            return False
        await self.uow.users.update(user, phone=normalize_phone(raw_phone))
        return True

    async def is_banned(self, telegram_id: int) -> bool:
        user = await self.uow.users.get_by_telegram_id(telegram_id)
        return bool(user and user.is_banned)

    async def ban_user(self, user_id: int) -> User | None:
        user = await self.uow.users.get_by_id(user_id)
        if not user:
            return None
        return await self.uow.users.update(user, is_banned=True)

    async def unban_user(self, user_id: int) -> User | None:
        user = await self.uow.users.get_by_id(user_id)
        if not user:
            return None
        return await self.uow.users.update(user, is_banned=False)

    async def set_role(self, user_id: int, role: UserRole) -> User | None:
        user = await self.uow.users.get_by_id(user_id)
        if not user:
            return None
        return await self.uow.users.update(user, role=role)

    async def mark_subscription_status(self, user: User, is_subscribed: bool) -> None:
        if user.is_subscribed_sponsor != is_subscribed:
            await self.uow.users.update(user, is_subscribed_sponsor=is_subscribed)
