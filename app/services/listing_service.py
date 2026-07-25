from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.database.models.listing import Listing
from app.database.uow import UnitOfWork
from app.schemas.listing_schema import ListingCreateSchema
from app.services.app_settings_service import AppSettingsService
from app.utils.constants import ListingStatus


class ListingLimitExceeded(Exception):
    pass


class ListingService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.app_settings = AppSettingsService(uow)

    async def create_listing(self, owner_id: int, dto: ListingCreateSchema) -> Listing:
        active_count = await self.uow.listings.count_active_by_owner(owner_id)
        max_active = await self.app_settings.get_max_active_listings()
        if active_count >= max_active:
            raise ListingLimitExceeded(
                f"Bepul foydalanuvchi uchun maksimal {max_active} ta faol e'lon ruxsat etilgan."
            )

        listing = await self.uow.listings.create(
            owner_id=owner_id,
            category=dto.category,
            deal_type=dto.deal_type,
            province=dto.province,
            district=dto.district,
            neighborhood=dto.neighborhood,
            address=dto.address,
            rooms=dto.rooms,
            floor=dto.floor,
            total_floors=dto.total_floors,
            area=dto.area,
            price=dto.price,
            currency=dto.currency,
            description=dto.description,
            latitude=dto.latitude,
            longitude=dto.longitude,
            status=ListingStatus.PENDING,
        )

        for order, file_id in enumerate(dto.photo_file_ids):
            await self.uow.photos.add_photo(listing.id, file_id, order)

        return listing

    async def approve_listing(self, listing_id: int, admin_id: int) -> Listing | None:
        listing = await self.uow.listings.get_by_id(listing_id)
        if not listing:
            return None
        lifetime_days = await self.app_settings.get_listing_lifetime_days()
        expires_at = datetime.now(timezone.utc) + timedelta(days=lifetime_days)
        listing = await self.uow.listings.update(
            listing, status=ListingStatus.ACTIVE, expires_at=expires_at
        )
        await self.uow.admin_logs.log(admin_id, "approve_listing", target_id=listing_id)
        return listing

    async def reject_listing(self, listing_id: int, admin_id: int, reason: str) -> Listing | None:
        listing = await self.uow.listings.get_by_id(listing_id)
        if not listing:
            return None
        listing = await self.uow.listings.update(listing, status=ListingStatus.REJECTED)
        await self.uow.admin_logs.log(admin_id, "reject_listing", target_id=listing_id, details=reason)
        return listing

    async def deactivate(self, listing_id: int, owner_id: int) -> Listing | None:
        listing = await self.uow.listings.get_by_id(listing_id)
        if not listing or listing.owner_id != owner_id:
            return None
        return await self.uow.listings.update(listing, status=ListingStatus.DEACTIVATED)

    async def reactivate(self, listing_id: int, owner_id: int) -> Listing | None:
        listing = await self.uow.listings.get_by_id(listing_id)
        if not listing or listing.owner_id != owner_id:
            return None
        lifetime_days = await self.app_settings.get_listing_lifetime_days()
        expires_at = datetime.now(timezone.utc) + timedelta(days=lifetime_days)
        return await self.uow.listings.update(
            listing, status=ListingStatus.PENDING, expires_at=expires_at
        )

    async def delete_listing(self, listing_id: int, owner_id: int) -> bool:
        listing = await self.uow.listings.get_by_id(listing_id)
        if not listing or listing.owner_id != owner_id:
            return False
        await self.uow.listings.update(listing, status=ListingStatus.DELETED)
        return True

    async def extend_expiry(self, listing_id: int, owner_id: int) -> Listing | None:
        listing = await self.uow.listings.get_by_id(listing_id)
        if not listing or listing.owner_id != owner_id:
            return None
        lifetime_days = await self.app_settings.get_listing_lifetime_days()
        new_expiry = datetime.now(timezone.utc) + timedelta(days=lifetime_days)
        return await self.uow.listings.update(listing, expires_at=new_expiry)

    async def set_premium(self, listing_id: int, admin_id: int, is_premium: bool = True) -> Listing | None:
        listing = await self.uow.listings.get_by_id(listing_id)
        if not listing:
            return None
        listing = await self.uow.listings.update(listing, is_premium=is_premium)
        await self.uow.admin_logs.log(admin_id, "set_premium", target_id=listing_id, details=str(is_premium))
        return listing

    async def get_my_listings(self, owner_id: int) -> list[Listing]:
        return await self.uow.listings.find_by_owner(owner_id)

    async def get_pending_queue(self, limit: int = 5, offset: int = 0) -> list[Listing]:
        return await self.uow.listings.find_pending(limit=limit, offset=offset)
