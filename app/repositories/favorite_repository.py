from __future__ import annotations

from sqlalchemy import and_, delete, select
from sqlalchemy.orm import selectinload

from app.database.models.favorite import Favorite
from app.database.models.listing import Listing
from app.repositories.base_repository import BaseRepository


class FavoriteRepository(BaseRepository[Favorite]):
    model = Favorite

    async def exists(self, user_id: int, listing_id: int) -> bool:
        result = await self.session.execute(
            select(Favorite.id).where(
                and_(Favorite.user_id == user_id, Favorite.listing_id == listing_id)
            )
        )
        return result.scalar_one_or_none() is not None

    async def add(self, user_id: int, listing_id: int) -> Favorite:
        return await self.create(user_id=user_id, listing_id=listing_id)

    async def remove(self, user_id: int, listing_id: int) -> None:
        await self.session.execute(
            delete(Favorite).where(
                and_(Favorite.user_id == user_id, Favorite.listing_id == listing_id)
            )
        )

    async def list_by_user(self, user_id: int) -> list[Listing]:
        result = await self.session.execute(
            select(Listing)
            .join(Favorite, Favorite.listing_id == Listing.id)
            .where(Favorite.user_id == user_id)
            .options(selectinload(Listing.photos))
            .order_by(Favorite.created_at.desc())
        )
        return list(result.scalars().all())
