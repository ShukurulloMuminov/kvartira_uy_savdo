from __future__ import annotations

from sqlalchemy import func, select

from app.database.models.view import View
from app.repositories.base_repository import BaseRepository


class ViewRepository(BaseRepository[View]):
    model = View

    async def add_view(self, listing_id: int, user_id: int) -> View:
        return await self.create(listing_id=listing_id, user_id=user_id)

    async def count_for_listing(self, listing_id: int) -> int:
        result = await self.session.execute(
            select(func.count(View.id)).where(View.listing_id == listing_id)
        )
        return result.scalar_one()
