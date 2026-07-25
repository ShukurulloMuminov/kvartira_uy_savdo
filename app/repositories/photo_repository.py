from __future__ import annotations

from sqlalchemy import delete, select

from app.database.models.listing_photo import ListingPhoto
from app.repositories.base_repository import BaseRepository


class PhotoRepository(BaseRepository[ListingPhoto]):
    model = ListingPhoto

    async def add_photo(self, listing_id: int, file_id: str, order: int) -> ListingPhoto:
        return await self.create(listing_id=listing_id, telegram_file_id=file_id, order=order)

    async def list_by_listing(self, listing_id: int) -> list[ListingPhoto]:
        result = await self.session.execute(
            select(ListingPhoto).where(ListingPhoto.listing_id == listing_id).order_by(ListingPhoto.order)
        )
        return list(result.scalars().all())

    async def delete_all_for_listing(self, listing_id: int) -> None:
        await self.session.execute(delete(ListingPhoto).where(ListingPhoto.listing_id == listing_id))
