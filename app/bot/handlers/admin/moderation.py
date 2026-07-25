from __future__ import annotations

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from app.bot.handlers.admin.permissions import is_moderator_or_admin
from app.bot.keyboards.admin_kb import moderation_kb
from app.bot.keyboards.main_menu_kb import BTN_ADMIN_MODERATION
from app.bot.utils.listing_media import send_listing_photos
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.listing_service import ListingService
from app.services.notification_service import NotificationService
from app.utils.formatters import format_listing_card

router = Router(name="admin_moderation")


@router.message(F.text == BTN_ADMIN_MODERATION)
@router.message(Command("moderation"))
async def show_moderation_queue(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_moderator_or_admin(user):
        return

    pending = await ListingService(uow).get_pending_queue(limit=5, offset=0)
    if not pending:
        await message.answer("✅ Moderatsiya navbati bo'sh.")
        return

    await message.answer(f"📋 Moderatsiyada: {len(pending)} ta e'lon (birinchi 5 tasi):")
    for listing in pending:
        await send_listing_photos(message, listing)
        await message.answer(
            format_listing_card(listing),
            reply_markup=moderation_kb(listing.id),
        )


@router.callback_query(F.data.startswith("mod_approve:"))
async def approve_listing(callback: CallbackQuery, user: User, uow: UnitOfWork, bot) -> None:
    if not is_moderator_or_admin(user):
        await callback.answer("❌ Ruxsat yo'q.", show_alert=True)
        return
    listing_id = int(callback.data.split(":", 1)[1])
    listing = await ListingService(uow).approve_listing(listing_id, user.id)
    if not listing:
        await callback.answer("❌ E'lon topilmadi.", show_alert=True)
        return
    await NotificationService(bot, uow).notify_listing_approved(listing)
    await callback.answer("✅ Tasdiqlandi.", show_alert=True)
    await callback.message.edit_text(f"✅ E'lon #{listing.id} tasdiqlandi va endi faol.")


@router.callback_query(F.data.startswith("mod_reject:"))
async def reject_listing(callback: CallbackQuery, user: User, uow: UnitOfWork, bot) -> None:
    if not is_moderator_or_admin(user):
        await callback.answer("❌ Ruxsat yo'q.", show_alert=True)
        return
    listing_id = int(callback.data.split(":", 1)[1])
    reason = "Moderatsiya qoidalariga mos kelmadi"
    listing = await ListingService(uow).reject_listing(listing_id, user.id, reason)
    if not listing:
        await callback.answer("❌ E'lon topilmadi.", show_alert=True)
        return
    await NotificationService(bot, uow).notify_listing_rejected(listing, reason)
    await callback.answer("❌ Rad etildi.", show_alert=True)
    await callback.message.edit_text(f"❌ E'lon #{listing.id} rad etildi.")


@router.callback_query(F.data.startswith("mod_premium:"))
async def make_premium(callback: CallbackQuery, user: User, uow: UnitOfWork) -> None:
    if not is_moderator_or_admin(user):
        await callback.answer("❌ Ruxsat yo'q.", show_alert=True)
        return
    listing_id = int(callback.data.split(":", 1)[1])
    listing = await ListingService(uow).set_premium(listing_id, user.id, True)
    if not listing:
        await callback.answer("❌ E'lon topilmadi.", show_alert=True)
        return

    await callback.answer(f"⭐️ E'lon #{listing.id} PREMIUM qilib belgilandi!", show_alert=True)
    current_text = callback.message.text or callback.message.caption or ""
    if "⭐️ PREMIUM BERILDI" not in current_text:
        new_text = current_text + "\n\n⭐️ <b>PREMIUM BERILDI</b>"
        try:
            await callback.message.edit_text(new_text, reply_markup=moderation_kb(listing.id))
        except Exception:
            await callback.message.answer(f"⭐️ E'lon #{listing.id} PREMIUM qilib belgilandi.")
