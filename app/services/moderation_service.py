from __future__ import annotations

from app.database.uow import UnitOfWork


class ModerationService:
    """Admin/moderator harakatlarini AdminLogs orqali auditga yozadigan qatlam."""

    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def log_action(self, admin_id: int, action: str, target_id: int | None = None, details: str | None = None) -> None:
        await self.uow.admin_logs.log(admin_id, action, target_id, details)

    async def recent_logs(self, limit: int = 30):
        return await self.uow.admin_logs.list_recent(limit=limit)
