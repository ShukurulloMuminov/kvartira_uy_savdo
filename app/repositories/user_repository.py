from __future__ import annotations

from sqlalchemy import func, or_, select

from app.database.models.user import User
from app.repositories.base_repository import BaseRepository
from app.utils.constants import UserRole


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_telegram_id(self, telegram_id: int) -> User | None:
        result = await self.session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def get_or_create(
        self, telegram_id: int, fullname: str, username: str | None
    ) -> tuple[User, bool]:
        user = await self.get_by_telegram_id(telegram_id)
        if user:
            return user, False
        user = await self.create(
            telegram_id=telegram_id,
            fullname=fullname,
            username=username,
            role=UserRole.USER,
        )
        return user, True

    async def search(self, query: str, limit: int = 10) -> list[User]:
        pattern = f"%{query}%"
        conditions = [User.fullname.ilike(pattern), User.username.ilike(pattern)]

        if query.lstrip("-").isdigit():
            conditions.append(User.telegram_id == int(query))

        result = await self.session.execute(
            select(User).where(or_(*conditions)).limit(limit)
        )
        return list(result.scalars().all())

    async def count_total(self) -> int:
        result = await self.session.execute(select(func.count(User.id)))
        return result.scalar_one()

    async def count_banned(self) -> int:
        result = await self.session.execute(
            select(func.count(User.id)).where(User.is_banned.is_(True))
        )
        return result.scalar_one()

    async def list_admins_and_moderators(self) -> list[User]:
        result = await self.session.execute(
            select(User).where(User.role.in_([UserRole.ADMIN, UserRole.MODERATOR]))
        )
        return list(result.scalars().all())
