from __future__ import annotations

from sqlalchemy import select

from app.database.models.report import Report
from app.repositories.base_repository import BaseRepository


class ReportRepository(BaseRepository[Report]):
    model = Report

    async def add_report(self, listing_id: int, reporter_id: int, reason: str) -> Report:
        return await self.create(listing_id=listing_id, reporter_id=reporter_id, reason=reason)

    async def list_recent(self, limit: int = 20, offset: int = 0) -> list[Report]:
        result = await self.session.execute(
            select(Report).order_by(Report.created_at.desc()).limit(limit).offset(offset)
        )
        return list(result.scalars().all())
