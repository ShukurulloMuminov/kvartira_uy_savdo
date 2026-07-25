from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.admin_log_repository import AdminLogRepository
from app.repositories.app_setting_repository import AppSettingRepository
from app.repositories.favorite_repository import FavoriteRepository
from app.repositories.listing_repository import ListingRepository
from app.repositories.photo_repository import PhotoRepository
from app.repositories.report_repository import ReportRepository
from app.repositories.saved_search_repository import SavedSearchRepository
from app.repositories.user_repository import UserRepository
from app.repositories.view_repository import ViewRepository


class UnitOfWork:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.listings = ListingRepository(session)
        self.photos = PhotoRepository(session)
        self.favorites = FavoriteRepository(session)
        self.views = ViewRepository(session)
        self.reports = ReportRepository(session)
        self.admin_logs = AdminLogRepository(session)
        self.saved_searches = SavedSearchRepository(session)
        self.app_settings = AppSettingRepository(session)

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()

    async def __aenter__(self) -> "UnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()
