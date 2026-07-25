from __future__ import annotations

from app.database.models.listing import Listing
from app.database.uow import UnitOfWork


class FavoriteService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def toggle(self, user_id: int, listing_id: int) -> bool:
        """True = qo'shildi, False = olib tashlandi."""
        exists = await self.uow.favorites.exists(user_id, listing_id)
        if exists:
            await self.uow.favorites.remove(user_id, listing_id)
            return False
        await self.uow.favorites.add(user_id, listing_id)
        return True

    async def list_favorites(self, user_id: int) -> list[Listing]:
        return await self.uow.favorites.list_by_user(user_id)
