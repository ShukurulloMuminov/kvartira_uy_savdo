from __future__ import annotations

from app.database.models.user import User
from app.utils.constants import UserRole


def is_moderator_or_admin(user: User | None) -> bool:
    return bool(user and user.role in (UserRole.ADMIN, UserRole.MODERATOR))


def is_admin(user: User | None) -> bool:
    return bool(user and user.role == UserRole.ADMIN)
