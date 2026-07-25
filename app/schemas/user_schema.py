from __future__ import annotations

from pydantic import BaseModel


class UserProfileSchema(BaseModel):
    telegram_id: int
    fullname: str
    username: str | None = None
    phone: str | None = None
