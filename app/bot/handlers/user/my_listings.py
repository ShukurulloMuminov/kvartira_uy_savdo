from __future__ import annotations

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.listing_card_kb import my_listing_kb
from app.bot.keyboards.main_menu_kb import BTN_MY_LISTINGS
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.listing_service import ListingService
from app.utils.formatters import format_listing_short

router = Router(name="my_listings")


@router.message(F.text == BTN_MY_LISTINGS)
async def show_my_listings(message: Message, user: User, uow: UnitOfWork) -> None:
    listings = await ListingService(uow).get_my_listings(user.id)

    if not listings:
        await message.answer("📄 Sizda hali e'lonlar yo'q. \"➕ E'lon berish\" orqali qo'shishingiz mumkin.")
        return

    await message.answer(f"📄 Sizning e'lonlaringiz ({len(listings)} ta):")
    for listing in listings:
        if listing.photos:
            await message.answer_photo(
                listing.photos[0].telegram_file_id,
                caption=format_listing_short(listing),
                reply_markup=my_listing_kb(listing.id, listing.status.value),
            )
        else:
            await message.answer(
                format_listing_short(listing),
                reply_markup=my_listing_kb(listing.id, listing.status.value),
            )


@router.callback_query(F.data.startswith("deactivate_listing:"))
async def deactivate_listing(callback: CallbackQuery, user: User, uow: UnitOfWork) -> None:
    listing_id = int(callback.data.split(":", 1)[1])
    listing = await ListingService(uow).deactivate(listing_id, user.id)
    if not listing:
        await callback.answer("❌ E'lon topilmadi yoki sizga tegishli emas.", show_alert=True)
        return
    await callback.answer("⏸ E'lon faolsizlantirildi.")


@router.callback_query(F.data.startswith("reactivate_listing:"))
async def reactivate_listing(callback: CallbackQuery, user: User, uow: UnitOfWork) -> None:
    listing_id = int(callback.data.split(":", 1)[1])
    listing = await ListingService(uow).reactivate(listing_id, user.id)
    if not listing:
        await callback.answer("❌ E'lon topilmadi yoki sizga tegishli emas.", show_alert=True)
        return
    await callback.answer("✅ E'lon qayta moderatsiyaga yuborildi.")


@router.callback_query(F.data.startswith("extend_listing:"))
async def extend_listing(callback: CallbackQuery, user: User, uow: UnitOfWork) -> None:
    listing_id = int(callback.data.split(":", 1)[1])
    listing = await ListingService(uow).extend_expiry(listing_id, user.id)
    if not listing:
        await callback.answer("❌ E'lon topilmadi yoki sizga tegishli emas.", show_alert=True)
        return
    await callback.answer("🔄 Muddat uzaytirildi.")


@router.callback_query(F.data.startswith("delete_listing:"))
async def delete_listing(callback: CallbackQuery, user: User, uow: UnitOfWork) -> None:
    listing_id = int(callback.data.split(":", 1)[1])
    success = await ListingService(uow).delete_listing(listing_id, user.id)
    if not success:
        await callback.answer("❌ E'lon topilmadi yoki sizga tegishli emas.", show_alert=True)
        return
    await callback.answer("🗑 E'lon o'chirildi.")


@router.callback_query(F.data.startswith("edit_listing:"))
async def edit_listing_stub(callback: CallbackQuery) -> None:
    await callback.answer(
        "✏️ Tahrirlash uchun e'lonni o'chirib, qaytadan joylashtirishni tavsiya qilamiz "
        "yoki admin bilan bog'laning.",
        show_alert=True,
    )
