from __future__ import annotations

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.listing_card_kb import listing_card_kb
from app.bot.keyboards.main_menu_kb import BTN_FAVORITES
from app.bot.states.profile_states import ReportFlow
from app.bot.utils.listing_media import send_listing_photos
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.favorite_service import FavoriteService
from app.services.report_service import ReportService
from app.services.search_service import SearchService
from app.utils.formatters import format_listing_card

router = Router(name="favorites")


@router.message(F.text == BTN_FAVORITES)
async def show_favorites(message: Message, user: User, uow: UnitOfWork) -> None:
    favorite_service = FavoriteService(uow)
    listings = await favorite_service.list_favorites(user.id)

    if not listings:
        await message.answer("❤️ Sizda saqlangan e'lonlar yo'q.")
        return

    await message.answer(f"❤️ Saqlangan e'lonlar ({len(listings)} ta):")
    search_service = SearchService(uow)
    for listing in listings:
        views_count = await search_service.get_view_count(listing.id)
        await send_listing_photos(message, listing)
        await message.answer(
            format_listing_card(listing, views_count),
            reply_markup=listing_card_kb(listing.id, is_favorite=True),
        )


@router.callback_query(F.data.startswith("fav:"))
async def toggle_favorite(callback: CallbackQuery, user: User, uow: UnitOfWork) -> None:
    listing_id = int(callback.data.split(":", 1)[1])
    added = await FavoriteService(uow).toggle(user.id, listing_id)
    text = "❤️ Saqlandi!" if added else "💔 Saqlanganlardan olib tashlandi."
    await callback.answer(text)


@router.callback_query(F.data.startswith("phone:"))
async def show_phone(callback: CallbackQuery, uow: UnitOfWork) -> None:
    listing_id = int(callback.data.split(":", 1)[1])
    listing = await uow.listings.get_by_id(listing_id)
    if not listing:
        await callback.answer("❌ E'lon topilmadi.", show_alert=True)
        return
    owner = await uow.users.get_by_id(listing.owner_id)
    phone = owner.phone if owner and owner.phone else "Telefon raqam ko'rsatilmagan"
    await callback.answer(f"📞 {phone}", show_alert=True)


@router.callback_query(F.data.startswith("location:"))
async def show_location(callback: CallbackQuery, uow: UnitOfWork) -> None:
    listing_id = int(callback.data.split(":", 1)[1])
    listing = await uow.listings.get_by_id(listing_id)
    if not listing or listing.latitude is None or listing.longitude is None:
        await callback.answer("📍 Bu e'lon uchun lokatsiya kiritilmagan.", show_alert=True)
        return
    await callback.message.answer_location(latitude=listing.latitude, longitude=listing.longitude)
    await callback.answer()


@router.callback_query(F.data.startswith("report:"))
async def start_report(callback: CallbackQuery, state: FSMContext) -> None:
    listing_id = int(callback.data.split(":", 1)[1])
    await state.update_data(report_listing_id=listing_id)
    await state.set_state(ReportFlow.waiting_reason)
    await callback.message.answer("🚩 Shikoyat sababini yozing:")
    await callback.answer()


@router.message(ReportFlow.waiting_reason, F.text)
async def save_report(message: Message, state: FSMContext, user: User, uow: UnitOfWork) -> None:
    data = await state.get_data()
    listing_id = data.get("report_listing_id")
    if listing_id is None:
        await state.clear()
        return

    await ReportService(uow).submit_report(listing_id, user.id, message.text[:500])
    await state.clear()
    await message.answer("✅ Shikoyatingiz qabul qilindi. Moderatorlarimiz ko'rib chiqadi.")
