from __future__ import annotations

from app.database.uow import UnitOfWork
from app.utils.constants import ListingStatus


class StatisticsService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def get_dashboard(self) -> dict:
        return {
            "total_users": await self.uow.users.count_total(),
            "banned_users": await self.uow.users.count_banned(),
            "total_listings": await self.uow.listings.count_total(),
            "active_listings": await self.uow.listings.count_by_status(ListingStatus.ACTIVE),
            "pending_listings": await self.uow.listings.count_by_status(ListingStatus.PENDING),
            "expired_listings": await self.uow.listings.count_by_status(ListingStatus.EXPIRED),
        }
