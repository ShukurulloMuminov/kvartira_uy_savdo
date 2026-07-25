from __future__ import annotations

from app.database.uow import UnitOfWork


class ReportService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def submit_report(self, listing_id: int, reporter_id: int, reason: str) -> None:
        await self.uow.reports.add_report(listing_id, reporter_id, reason)

    async def list_recent(self, limit: int = 20, offset: int = 0):
        return await self.uow.reports.list_recent(limit=limit, offset=offset)
