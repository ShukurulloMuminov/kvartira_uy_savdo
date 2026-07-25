from __future__ import annotations

from app.database.models.listing import Listing
from app.database.uow import UnitOfWork
from app.schemas.search_schema import SearchFilters


class SearchService:
    """Qidiruv logikasi: filtrlash + pagination.

    Kelajakda bu servis implementatsiyasini PostgreSQL'dan Elasticsearch/Meilisearch'ga
    almashtirish mumkin — tashqi interfeys (metod imzosi) o'zgarmaydi.
    """

    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def search(
        self, filters: SearchFilters, page: int = 1, page_size: int = 5
    ) -> tuple[list[Listing], int]:
        offset = (page - 1) * page_size
        listings = await self.uow.listings.search(filters, limit=page_size, offset=offset)
        total = await self.uow.listings.count_search(filters)
        return listings, total

    async def register_view(self, listing_id: int, user_id: int) -> None:
        await self.uow.views.add_view(listing_id, user_id)

    async def get_view_count(self, listing_id: int) -> int:
        return await self.uow.views.count_for_listing(listing_id)
