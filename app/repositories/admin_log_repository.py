from __future__ import annotations

from sqlalchemy import select

from app.database.models.admin_log import AdminLog
from app.repositories.base_repository import BaseRepository


class AdminLogRepository(BaseRepository[AdminLog]):
    model = AdminLog

    async def log(self, admin_id: int, action: str, target_id: int | None = None, details: str | None = None) -> AdminLog:
        return await self.create(admin_id=admin_id, action=action, target_id=target_id, details=details)

    async def list_recent(self, limit: int = 30) -> list[AdminLog]:
        result = await self.session.execute(
            select(AdminLog).order_by(AdminLog.created_at.desc()).limit(limit)
        )
        return list(result.scalars().all())
