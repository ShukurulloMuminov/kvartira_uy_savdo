from __future__ import annotations

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.listing_card_kb import listing_card_kb
from app.bot.keyboards.main_menu_kb import BTN_SEARCH
from app.bot.keyboards.pagination_kb import pagination_kb
from app.bot.keyboards.search_filters_kb import (
    category_kb,
    deal_type_kb,
    districts_kb,
    provinces_kb,
    skip_kb,
)
from app.bot.states.search_states import SearchFlow
from app.bot.utils.listing_media import send_listing_photos
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.schemas.search_schema import SearchFilters
from app.services.favorite_service import FavoriteService
from app.services.search_service import SearchService
from app.utils.formatters import format_listing_card
from app.utils.pagination import total_pages

router = Router(name="search")

PAGE_SIZE = 5


# ---------- Boshlash ----------
@router.message(F.text == BTN_SEARCH)
async def start_search(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(SearchFlow.choosing_province)
    await message.answer("🔎 <b>Qidiruv</b>\n\nViloyatni tanlang:", reply_markup=provinces_kb())


@router.callback_query(SearchFlow.choosing_province, F.data.startswith("province:"))
async def search_province(callback: CallbackQuery, state: FSMContext) -> None:
    province = callback.data.split(":", 1)[1]
    await state.update_data(province=province)
    await state.set_state(SearchFlow.choosing_district)
    await callback.message.edit_text("Tumanni tanlang:", reply_markup=districts_kb(province))


@router.callback_query(SearchFlow.choosing_district, F.data.startswith("district:"))
async def search_district(callback: CallbackQuery, state: FSMContext) -> None:
    district = callback.data.split(":", 1)[1]
    await state.update_data(district=None if district == "skip" else district)
    await state.set_state(SearchFlow.choosing_category)
    await callback.message.edit_text(
        "Kategoriyani tanlang:", reply_markup=category_kb(prefix="search_category")
    )


@router.callback_query(SearchFlow.choosing_category, F.data.startswith("search_category:"))
async def search_category(callback: CallbackQuery, state: FSMContext) -> None:
    category = callback.data.split(":", 1)[1]
    await state.update_data(category=category)
    await state.set_state(SearchFlow.choosing_deal_type)
    await callback.message.edit_text(
        "Sotiladimi yoki ijaraga?", reply_markup=deal_type_kb(prefix="search_deal_type")
    )


@router.callback_query(SearchFlow.choosing_deal_type, F.data.startswith("search_deal_type:"))
async def search_deal_type(callback: CallbackQuery, state: FSMContext, uow: UnitOfWork, user: User) -> None:
    deal_type = callback.data.split(":", 1)[1]
    await state.update_data(deal_type=deal_type, current_page=1)
    await state.set_state(SearchFlow.browsing_results)
    await callback.message.edit_text("🔄 Qidirilmoqda...")
    await _show_results(callback.message, state, uow, user, page=1, edit=False)


@router.callback_query(SearchFlow.browsing_results, F.data.startswith("search_results:page:"))
async def paginate_results(callback: CallbackQuery, state: FSMContext, uow: UnitOfWork, user: User) -> None:
    page = int(callback.data.split(":")[-1])
    await _show_results(callback.message, state, uow, user, page, edit=True)


async def _show_results(message: Message, state: FSMContext, uow: UnitOfWork, user: User, page: int, edit: bool) -> None:
    data = await state.get_data()
    filters = SearchFilters(
        province=data.get("province"),
        district=data.get("district"),
        category=data.get("category"),
        deal_type=data.get("deal_type"),
    )
    service = SearchService(uow)
    listings, total = await service.search(filters, page=page, page_size=PAGE_SIZE)

    if not listings:
        text = "😕 Ushbu filtrlar bo'yicha e'lon topilmadi."
        if edit:
            await message.edit_text(text)
        else:
            await message.answer(text)
        return

    pages = total_pages(total, PAGE_SIZE)
    header = f"🔎 Natijalar: {total} ta topildi ({page}/{pages})"
    if edit:
        await message.edit_text(header)
    else:
        await message.answer(header)

    fav_service = FavoriteService(uow)
    for listing in listings:
        await service.register_view(listing.id, user.id)
        views_count = await service.get_view_count(listing.id)
        is_fav = await fav_service.uow.favorites.exists(user.id, listing.id)
        await send_listing_photos(message, listing)
        text = format_listing_card(listing, views_count)
        await message.answer(text, reply_markup=listing_card_kb(listing.id, is_fav))

    if pages > 1:
        await message.answer("Sahifalar:", reply_markup=pagination_kb(page, pages, prefix="search_results"))


# choosing_deal_type dan keyin haqiqiy natijalarni chiqarish uchun alohida entrypoint
@router.callback_query(SearchFlow.browsing_results, F.data.startswith("search_deal_type:"))
async def search_deal_type_show(callback: CallbackQuery, state: FSMContext, uow: UnitOfWork, user: User) -> None:
    await _show_results(callback.message, state, uow, user, page=1, edit=False)
