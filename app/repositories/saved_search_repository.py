from __future__ import annotations

from sqlalchemy import select

from app.database.models.saved_search import SavedSearch
from app.repositories.base_repository import BaseRepository


class SavedSearchRepository(BaseRepository[SavedSearch]):
    model = SavedSearch

    async def list_active(self) -> list[SavedSearch]:
        result = await self.session.execute(
            select(SavedSearch).where(SavedSearch.is_active.is_(True))
        )
        return list(result.scalars().all())

    async def list_by_user(self, user_id: int) -> list[SavedSearch]:
        result = await self.session.execute(
            select(SavedSearch).where(SavedSearch.user_id == user_id)
        )
        return list(result.scalars().all())
