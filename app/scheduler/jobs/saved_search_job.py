from __future__ import annotations

import logging

from aiogram import Bot

from app.database.engine import async_session_factory
from app.database.uow import UnitOfWork
from app.services.notification_service import NotificationService
from app.utils.constants import ListingStatus

logger = logging.getLogger(__name__)


async def notify_saved_searches_job(bot: Bot, listing_id: int) -> None:
    """Yangi ACTIVE bo'lgan e'lonni barcha faol saqlangan qidiruvlar bilan solishtiradi
    va mos kelganlarga darhol xabar yuboradi.

    Bu funksiya moderatsiya tasdiqlanganda (approve_listing) triggerlanishi tavsiya etiladi,
    lekin alohida davriy job sifatida ham (masalan har soatda) ishlatilishi mumkin.
    """
    async with async_session_factory() as session:
        uow = UnitOfWork(session)
        listing = await uow.listings.get_by_id(listing_id)
        if not listing or listing.status != ListingStatus.ACTIVE:
            return

        notification_service = NotificationService(bot, uow)
        await notification_service.notify_matching_saved_searches(listing)
        await session.commit()
