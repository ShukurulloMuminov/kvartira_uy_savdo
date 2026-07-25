from __future__ import annotations

from app.config.settings import settings
from app.database.uow import UnitOfWork

KEY_LISTING_LIFETIME_DAYS = "listing_lifetime_days"
KEY_MAX_ACTIVE_LISTINGS = "max_active_listings_free_user"


class AppSettingsService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def get_listing_lifetime_days(self) -> int:
        value = await self.uow.app_settings.get_value(KEY_LISTING_LIFETIME_DAYS)
        return int(value) if value is not None else settings.LISTING_LIFETIME_DAYS

    async def set_listing_lifetime_days(self, days: int) -> None:
        await self.uow.app_settings.set_value(KEY_LISTING_LIFETIME_DAYS, str(days))

    async def get_max_active_listings(self) -> int:
        value = await self.uow.app_settings.get_value(KEY_MAX_ACTIVE_LISTINGS)
        return int(value) if value is not None else settings.MAX_ACTIVE_LISTINGS_FREE_USER

    async def set_max_active_listings(self, count: int) -> None:
        await self.uow.app_settings.set_value(KEY_MAX_ACTIVE_LISTINGS, str(count))
