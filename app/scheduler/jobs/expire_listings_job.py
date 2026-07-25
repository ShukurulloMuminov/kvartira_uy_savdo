from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from app.database.engine import async_session_factory
from app.database.uow import UnitOfWork
from app.services.notification_service import NotificationService
from app.utils.constants import ListingStatus

logger = logging.getLogger(__name__)


def _reactivate_kb(listing_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Qayta faollashtirish", callback_data=f"reactivate_listing:{listing_id}")]
        ]
    )


async def expire_listings_job(bot: Bot) -> None:
    """Har kuni ishlaydi: 30 kun (LISTING_LIFETIME_DAYS) o'tgan e'lonlarni
    EXPIRED holatiga o'tkazadi va egasiga xabar + qayta faollashtirish tugmasini yuboradi.
    """
    async with async_session_factory() as session:
        uow = UnitOfWork(session)
        expired_listings = await uow.listings.find_expired()

        logger.info("Muddati o'tgan e'lonlar soni: %s", len(expired_listings))

        notification_service = NotificationService(bot, uow)

        for listing in expired_listings:
            await uow.listings.update(listing, status=ListingStatus.EXPIRED)
            await notification_service.notify_listing_expired(listing, _reactivate_kb(listing.id))

        await session.commit()
