from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramAPIError
from aiogram.types import InlineKeyboardMarkup

from app.database.models.listing import Listing
from app.database.models.saved_search import SavedSearch
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.utils.formatters import format_listing_card
from app.utils.constants import Currency, DealType, ListingCategory

logger = logging.getLogger(__name__)


class NotificationService:
    """Foydalanuvchilarga fon vazifalar (scheduler) tomonidan yuboriladigan xabarlar."""

    def __init__(self, bot: Bot, uow: UnitOfWork) -> None:
        self.bot = bot
        self.uow = uow

    async def _safe_send(self, telegram_id: int, text: str, keyboard: InlineKeyboardMarkup | None = None) -> None:
        try:
            await self.bot.send_message(telegram_id, text, reply_markup=keyboard)
        except TelegramForbiddenError:
            logger.info("Foydalanuvchi botni bloklagan: %s", telegram_id)
        except TelegramAPIError as exc:
            logger.warning("Xabar yuborishda xato: user=%s err=%s", telegram_id, exc)

    async def notify_listing_expired(self, listing: Listing, keyboard: InlineKeyboardMarkup) -> None:
        owner = await self.uow.users.get_by_id(listing.owner_id)
        if not owner:
            return
        text = (
            f"⌛ <b>#{listing.id}</b> raqamli e'loningizning muddati tugadi.\n"
            "Uni qayta faollashtirishingiz mumkin:"
        )
        await self._safe_send(owner.telegram_id, text, keyboard)

    async def notify_listing_approved(self, listing: Listing) -> None:
        owner = await self.uow.users.get_by_id(listing.owner_id)
        if not owner:
            return
        await self._safe_send(owner.telegram_id, f"✅ #{listing.id} raqamli e'loningiz tasdiqlandi va endi faol!")

    async def notify_listing_rejected(self, listing: Listing, reason: str) -> None:
        owner = await self.uow.users.get_by_id(listing.owner_id)
        if not owner:
            return
        await self._safe_send(
            owner.telegram_id,
            f"❌ #{listing.id} raqamli e'loningiz rad etildi.\nSabab: {reason}",
        )

    def _matches(self, listing: Listing, search: SavedSearch) -> bool:
        if search.province and listing.province != search.province:
            return False
        if search.district and listing.district != search.district:
            return False
        if search.category and listing.category != search.category:
            return False
        if search.deal_type and listing.deal_type != search.deal_type:
            return False
        if search.rooms and listing.rooms != search.rooms:
            return False
        if search.min_price and listing.price < search.min_price:
            return False
        if search.max_price and listing.price > search.max_price:
            return False
        return True

    async def notify_matching_saved_searches(self, listing: Listing) -> None:
        """Yangi ACTIVE e'lon saqlangan qidiruv shartiga mos kelsa, egasiga xabar beradi."""
        active_searches = await self.uow.saved_searches.list_active()
        for search in active_searches:
            if search.user_id == listing.owner_id:
                continue
            if self._matches(listing, search):
                user = await self.uow.users.get_by_id(search.user_id)
                if not user:
                    continue
                text = "🔔 Saqlangan qidiruvingizga mos yangi e'lon paydo bo'ldi:\n\n" + format_listing_card(listing)
                await self._safe_send(user.telegram_id, text)
