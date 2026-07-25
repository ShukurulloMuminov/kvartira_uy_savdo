from __future__ import annotations

import logging

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from pydantic import ValidationError

from app.bot.keyboards.listing_form_kb import (
    confirmation_kb,
    currency_kb,
    location_kb,
    photos_done_kb,
)
from app.bot.keyboards.main_menu_kb import BTN_ADD, main_menu_kb
from app.bot.keyboards.search_filters_kb import (
    category_kb,
    deal_type_kb,
    districts_kb,
    provinces_kb,
    skip_kb,
)
from app.bot.states.listing_states import ListingCreation
from app.config.settings import settings
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.schemas.listing_schema import ListingCreateSchema
from app.services.listing_service import ListingLimitExceeded, ListingService
from app.utils.constants import (
    CATEGORY_LABELS,
    CURRENCY_LABELS,
    DEAL_TYPE_LABELS,
    Currency,
    DealType,
    ListingCategory,
)
from app.utils.formatters import format_price
from app.utils.validators import parse_positive_decimal, parse_positive_int, sanitize_text
from app.utils.security import looks_like_spam

logger = logging.getLogger(__name__)
router = Router(name="listing_create")

ROOMS_REQUIRED_CATEGORIES = {ListingCategory.APARTMENT, ListingCategory.HOUSE}


@router.message(F.text == BTN_ADD)
async def start_listing_creation(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(ListingCreation.waiting_category)
    await message.answer(
        "➕ <b>Yangi e'lon qo'shish</b>\n\n1️⃣ Kategoriyani tanlang:",
        reply_markup=category_kb(prefix="new_category"),
    )


@router.callback_query(ListingCreation.waiting_category, F.data.startswith("new_category:"))
async def process_category(callback: CallbackQuery, state: FSMContext) -> None:
    category = callback.data.split(":", 1)[1]
    await state.update_data(category=category)
    await state.set_state(ListingCreation.waiting_deal_type)
    await callback.message.edit_text(
        f"✅ Kategoriya: {CATEGORY_LABELS.get(ListingCategory(category), category)}\n\n"
        "2️⃣ Sotiladimi yoki ijaraga?",
        reply_markup=deal_type_kb(prefix="new_deal_type"),
    )


@router.callback_query(ListingCreation.waiting_deal_type, F.data.startswith("new_deal_type:"))
async def process_deal_type(callback: CallbackQuery, state: FSMContext) -> None:
    deal_type = callback.data.split(":", 1)[1]
    await state.update_data(deal_type=deal_type)
    await state.set_state(ListingCreation.waiting_province)
    await callback.message.edit_text(
        f"✅ {DEAL_TYPE_LABELS.get(DealType(deal_type), deal_type)}\n\n3️⃣ Viloyatni tanlang:",
        reply_markup=provinces_kb(),
    )


@router.callback_query(ListingCreation.waiting_province, F.data.startswith("province:"))
async def process_province(callback: CallbackQuery, state: FSMContext) -> None:
    province = callback.data.split(":", 1)[1]
    await state.update_data(province=province)
    await state.set_state(ListingCreation.waiting_district)
    await callback.message.edit_text(
        f"✅ Viloyat: {province}\n\n4️⃣ Tumanni tanlang:",
        reply_markup=districts_kb(province),
    )


@router.callback_query(ListingCreation.waiting_district, F.data.startswith("district:"))
async def process_district(callback: CallbackQuery, state: FSMContext) -> None:
    district = callback.data.split(":", 1)[1]
    district_value = None if district == "skip" else district
    await state.update_data(district=district_value)
    await state.set_state(ListingCreation.waiting_neighborhood)
    await callback.message.edit_text(
        "5️⃣ Mahalla nomini kiriting (yoki o'tkazib yuboring):",
        reply_markup=skip_kb("neighborhood_skip"),
    )


@router.message(ListingCreation.waiting_neighborhood, F.text)
async def process_neighborhood(message: Message, state: FSMContext) -> None:
    await state.update_data(neighborhood=sanitize_text(message.text, 150))
    await state.set_state(ListingCreation.waiting_address)
    await message.answer("6️⃣ Aniq manzilni kiriting (ko'cha, uy raqami):")


@router.callback_query(ListingCreation.waiting_neighborhood, F.data == "neighborhood_skip")
async def skip_neighborhood(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(neighborhood=None)
    await state.set_state(ListingCreation.waiting_address)
    await callback.message.edit_text("6️⃣ Aniq manzilni kiriting (ko'cha, uy raqami):")


@router.message(ListingCreation.waiting_address, F.text)
async def process_address(message: Message, state: FSMContext) -> None:
    if looks_like_spam(message.text):
        await message.answer("⚠️ Matn shubhali ko'rinmoqda, iltimos qaytadan kiriting.")
        return
    await state.update_data(address=sanitize_text(message.text, 255))

    data = await state.get_data()
    category = ListingCategory(data["category"])

    if category in ROOMS_REQUIRED_CATEGORIES:
        await state.set_state(ListingCreation.waiting_rooms)
        await message.answer("7️⃣ Xonalar sonini kiriting (raqam bilan):")
    else:
        await state.update_data(rooms=None, floor=None, total_floors=None)
        await state.set_state(ListingCreation.waiting_area)
        await message.answer("8️⃣ Maydonni kiriting (m² da, masalan: 6.5):")


# ---------- 8. Xonalar soni ----------
@router.message(ListingCreation.waiting_rooms, F.text)
async def process_rooms(message: Message, state: FSMContext) -> None:
    rooms = parse_positive_int(message.text)
    if rooms is None or rooms > 20:
        await message.answer("❌ Noto'g'ri qiymat. Iltimos, 1 dan 20 gacha bo'lgan raqam kiriting.")
        return
    await state.update_data(rooms=rooms)
    await state.set_state(ListingCreation.waiting_total_floors)
    await message.answer("9️⃣ Bino jami necha qavatli?")


# ---------- 9. Jami qavat (avval so'raladi, shunda keyingi bosqichda tekshirish mumkin) ----------
@router.message(ListingCreation.waiting_total_floors, F.text)
async def process_total_floors(message: Message, state: FSMContext) -> None:
    total_floors = parse_positive_int(message.text)
    if total_floors is None or total_floors > 200:
        await message.answer("❌ Noto'g'ri qiymat. Iltimos, 1 dan 200 gacha bo'lgan raqam kiriting.")
        return
    await state.update_data(total_floors=total_floors)
    await state.set_state(ListingCreation.waiting_floor)
    await message.answer(f"🔟 Nechanchi qavatda joylashgan? (1 dan {total_floors} gacha)")


# ---------- 10. Qavat — jami qavatdan katta bo'lmasligi tekshiriladi ----------
@router.message(ListingCreation.waiting_floor, F.text)
async def process_floor(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    total_floors = data.get("total_floors")

    floor = parse_positive_int(message.text)
    if floor is None:
        await message.answer("❌ Noto'g'ri qiymat. Raqam kiriting.")
        return
    if total_floors is not None and floor > total_floors:
        await message.answer(
            f"❌ Qavat raqami ({floor}) bino jami qavatlar sonidan ({total_floors}) katta bo'lishi mumkin emas. "
            f"Iltimos, 1 dan {total_floors} gacha bo'lgan raqam kiriting."
        )
        return

    await state.update_data(floor=floor)
    await state.set_state(ListingCreation.waiting_area)
    await message.answer("1️⃣1️⃣ Maydonni kiriting (m² da, masalan: 65.5):")


@router.message(ListingCreation.waiting_area, F.text)
async def process_area(message: Message, state: FSMContext) -> None:
    area = parse_positive_decimal(message.text)
    if area is None:
        await message.answer("❌ Noto'g'ri qiymat. Masalan: 65.5")
        return
    await state.update_data(area=str(area))
    await state.set_state(ListingCreation.waiting_price)
    await message.answer("1️⃣2️⃣ Narxni kiriting (faqat raqam):")


@router.message(ListingCreation.waiting_price, F.text)
async def process_price(message: Message, state: FSMContext) -> None:
    price = parse_positive_decimal(message.text)
    if price is None:
        await message.answer("❌ Noto'g'ri qiymat. Faqat musbat son kiriting.")
        return
    await state.update_data(price=str(price))
    await state.set_state(ListingCreation.waiting_currency)
    await message.answer("1️⃣3️⃣ Valyutani tanlang:", reply_markup=currency_kb())


@router.callback_query(ListingCreation.waiting_currency, F.data.startswith("currency:"))
async def process_currency(callback: CallbackQuery, state: FSMContext) -> None:
    currency = callback.data.split(":", 1)[1]
    await state.update_data(currency=currency)
    await state.set_state(ListingCreation.waiting_description)
    await callback.message.edit_text(
        f"✅ Valyuta: {CURRENCY_LABELS.get(Currency(currency), currency)}\n\n"
        "1️⃣4️⃣ E'lon uchun tavsif yozing (kamida 10 belgi):"
    )


@router.message(ListingCreation.waiting_description, F.text)
async def process_description(message: Message, state: FSMContext) -> None:
    text = sanitize_text(message.text, 2000)
    if len(text) < 10:
        await message.answer("❌ Tavsif juda qisqa. Kamida 10 belgi yozing.")
        return
    if looks_like_spam(text):
        await message.answer("⚠️ Matn shubhali ko'rinmoqda (juda ko'p havola/takrorlanish). Qaytadan yozing.")
        return
    await state.update_data(description=text)
    await state.set_state(ListingCreation.waiting_location)
    await message.answer(
        "1️⃣5️⃣ Mulk joylashgan lokatsiyani yuboring (📎 → Location) "
        "yoki o'tkazib yuboring:",
        reply_markup=location_kb(),
    )


@router.message(ListingCreation.waiting_location, F.location)
async def process_location(message: Message, state: FSMContext) -> None:
    await state.update_data(
        latitude=message.location.latitude, longitude=message.location.longitude
    )
    await _ask_for_photos(message, state)


@router.callback_query(ListingCreation.waiting_location, F.data == "location_skip")
async def skip_location(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(latitude=None, longitude=None)
    await callback.message.edit_text("Lokatsiya o'tkazib yuborildi.")
    await _ask_for_photos(callback.message, state)


async def _ask_for_photos(message: Message, state: FSMContext) -> None:
    await state.update_data(photo_file_ids=[])
    await state.set_state(ListingCreation.waiting_photos)
    await message.answer(
        f"📸 Rasmlarni yuboring (1 tadan {settings.MAX_PHOTOS_PER_LISTING} tagacha).\n"
        "Barcha rasmlarni yuborib bo'lgach, pastdagi tugmani bosing:",
        reply_markup=photos_done_kb(),
    )


@router.message(ListingCreation.waiting_photos, F.photo)
async def process_photo(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    photo_ids: list[str] = data.get("photo_file_ids", [])

    if len(photo_ids) >= settings.MAX_PHOTOS_PER_LISTING:
        await message.answer(f"❌ Maksimal {settings.MAX_PHOTOS_PER_LISTING} ta rasm yuborishingiz mumkin.")
        return

    photo_ids.append(message.photo[-1].file_id)
    await state.update_data(photo_file_ids=photo_ids)
    await message.answer(
        f"✅ Rasm qabul qilindi ({len(photo_ids)}/{settings.MAX_PHOTOS_PER_LISTING}). "
        "Yana yuborishingiz yoki tugatishingiz mumkin.",
        reply_markup=photos_done_kb(),
    )


@router.callback_query(ListingCreation.waiting_photos, F.data == "photos_done")
async def finish_photos(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    if not data.get("photo_file_ids"):
        await callback.answer("❌ Kamida 1 ta rasm yuklashingiz kerak.", show_alert=True)
        return

    await state.set_state(ListingCreation.confirmation)
    summary = _build_summary(data)
    await callback.message.edit_text(
        f"📋 <b>E'lon ma'lumotlarini tekshiring:</b>\n\n{summary}",
        reply_markup=confirmation_kb(),
    )


def _build_summary(data: dict) -> str:
    currency = data.get("currency", "usd")
    price = data.get("price", "0")
    lines = [
        f"Kategoriya: {CATEGORY_LABELS.get(ListingCategory(data['category']), data['category'])}",
        f"Turi: {DEAL_TYPE_LABELS.get(DealType(data['deal_type']), data['deal_type'])}",
        f"Manzil: {data.get('province')}, {data.get('district') or '-'}, {data.get('neighborhood') or '-'}",
        f"Aniq manzil: {data.get('address')}",
    ]
    if data.get("rooms"):
        lines.append(f"Xonalar: {data['rooms']}")
    if data.get("floor") and data.get("total_floors"):
        lines.append(f"Qavat: {data['floor']}/{data['total_floors']}")
    lines.append(f"Maydon: {data.get('area')} m²")
    lines.append(f"Narx: {format_price(price, Currency(currency))}")
    lines.append(f"Rasmlar soni: {len(data.get('photo_file_ids', []))}")
    lines.append("")
    lines.append(f"Tavsif: {data.get('description')}")
    return "\n".join(lines)


@router.callback_query(ListingCreation.confirmation, F.data == "listing_confirm")
async def confirm_listing(
    callback: CallbackQuery, state: FSMContext, user: User, uow: UnitOfWork
) -> None:
    data = await state.get_data()

    try:
        dto = ListingCreateSchema(
            category=data["category"],
            deal_type=data["deal_type"],
            province=data["province"],
            district=data.get("district") or "",
            neighborhood=data.get("neighborhood"),
            address=data.get("address"),
            rooms=data.get("rooms"),
            floor=data.get("floor"),
            total_floors=data.get("total_floors"),
            area=data["area"],
            price=data["price"],
            currency=data["currency"],
            description=data["description"],
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            photo_file_ids=data.get("photo_file_ids", []),
        )
    except ValidationError as exc:
        logger.warning("Listing validation error: %s", exc)
        await callback.answer("❌ Ma'lumotlarda xatolik bor. Qaytadan urinib ko'ring.", show_alert=True)
        await state.clear()
        return

    try:
        listing = await ListingService(uow).create_listing(user.id, dto)
    except ListingLimitExceeded as exc:
        await callback.message.edit_text(f"❌ {exc}")
        await state.clear()
        return

    await state.clear()
    await callback.message.edit_text(
        f"✅ E'lon #{listing.id} qabul qilindi va moderatsiyaga yuborildi.\n"
        "Tasdiqlangach sizga xabar beramiz."
    )
    await callback.message.answer("Bosh menyu:", reply_markup=main_menu_kb(user.role))


@router.callback_query(ListingCreation.confirmation, F.data == "listing_cancel")
async def cancel_listing(callback: CallbackQuery, state: FSMContext, user: User) -> None:
    await state.clear()
    await callback.message.edit_text("❌ E'lon qo'shish bekor qilindi.")
    await callback.message.answer("Bosh menyu:", reply_markup=main_menu_kb(user.role))
