from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import selectinload

from app.database.models.listing import Listing
from app.repositories.base_repository import BaseRepository
from app.schemas.search_schema import SearchFilters
from app.utils.constants import ListingStatus


class ListingRepository(BaseRepository[Listing]):
    model = Listing

    async def get_with_photos(self, listing_id: int) -> Listing | None:
        result = await self.session.execute(
            select(Listing)
            .where(Listing.id == listing_id)
            .options(selectinload(Listing.photos))
        )
        return result.scalar_one_or_none()

    def _apply_filters(self, stmt, filters: SearchFilters):
        conditions = [Listing.status == ListingStatus.ACTIVE]

        if filters.province:
            conditions.append(Listing.province == filters.province)
        if filters.district:
            conditions.append(Listing.district == filters.district)
        if filters.category:
            conditions.append(Listing.category == filters.category)
        if filters.deal_type:
            conditions.append(Listing.deal_type == filters.deal_type)
        if filters.min_price is not None:
            conditions.append(Listing.price >= filters.min_price)
        if filters.max_price is not None:
            conditions.append(Listing.price <= filters.max_price)
        if filters.rooms is not None:
            conditions.append(Listing.rooms == filters.rooms)
        if filters.min_area is not None:
            conditions.append(Listing.area >= filters.min_area)
        if filters.max_area is not None:
            conditions.append(Listing.area <= filters.max_area)
        if filters.only_premium:
            conditions.append(Listing.is_premium.is_(True))
        if filters.keyword:
            pattern = f"%{filters.keyword}%"
            conditions.append(
                or_(
                    Listing.neighborhood.ilike(pattern),
                    Listing.address.ilike(pattern),
                    Listing.description.ilike(pattern),
                )
            )

        return stmt.where(and_(*conditions))

    async def search(
        self, filters: SearchFilters, limit: int = 10, offset: int = 0
    ) -> list[Listing]:
        stmt = select(Listing).options(selectinload(Listing.photos))
        stmt = self._apply_filters(stmt, filters)
        stmt = stmt.order_by(Listing.is_premium.desc(), Listing.created_at.desc())
        stmt = stmt.limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().unique().all())

    async def count_search(self, filters: SearchFilters) -> int:
        stmt = select(func.count(Listing.id))
        stmt = self._apply_filters(stmt, filters)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def find_by_owner(self, owner_id: int) -> list[Listing]:
        result = await self.session.execute(
            select(Listing)
            .where(Listing.owner_id == owner_id, Listing.status != ListingStatus.DELETED)
            .options(selectinload(Listing.photos))
            .order_by(Listing.created_at.desc())
        )
        return list(result.scalars().all())

    async def find_pending(self, limit: int = 10, offset: int = 0) -> list[Listing]:
        result = await self.session.execute(
            select(Listing)
            .where(Listing.status == ListingStatus.PENDING)
            .options(selectinload(Listing.photos))
            .order_by(Listing.created_at.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def find_expired(self) -> list[Listing]:
        now = datetime.now(timezone.utc)
        result = await self.session.execute(
            select(Listing).where(
                Listing.status == ListingStatus.ACTIVE,
                Listing.expires_at.is_not(None),
                Listing.expires_at < now,
            )
        )
        return list(result.scalars().all())

    async def count_active_by_owner(self, owner_id: int) -> int:
        result = await self.session.execute(
            select(func.count(Listing.id)).where(
                Listing.owner_id == owner_id,
                Listing.status.in_([ListingStatus.ACTIVE, ListingStatus.PENDING]),
            )
        )
        return result.scalar_one()

    async def count_by_status(self, status: ListingStatus) -> int:
        result = await self.session.execute(
            select(func.count(Listing.id)).where(Listing.status == status)
        )
        return result.scalar_one()

    async def count_total(self) -> int:
        result = await self.session.execute(select(func.count(Listing.id)))
        return result.scalar_one()
