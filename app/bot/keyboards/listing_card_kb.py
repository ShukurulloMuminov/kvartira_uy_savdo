from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def listing_card_kb(listing_id: int, is_favorite: bool = False) -> InlineKeyboardMarkup:
    fav_label = "💔 Saqlashni bekor qilish" if is_favorite else "❤️ Saqlash"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=fav_label, callback_data=f"fav:{listing_id}"),
                InlineKeyboardButton(text="📞 Telefon", callback_data=f"phone:{listing_id}"),
            ],
            [
                InlineKeyboardButton(text="📍 Lokatsiya", callback_data=f"location:{listing_id}"),
                InlineKeyboardButton(text="🚩 Shikoyat", callback_data=f"report:{listing_id}"),
            ],
        ]
    )


def my_listing_kb(listing_id: int, status: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"edit_listing:{listing_id}"),
            InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"delete_listing:{listing_id}"),
        ]
    ]
    if status == "active":
        rows.append([InlineKeyboardButton(text="⏸ Faolsizlantirish", callback_data=f"deactivate_listing:{listing_id}")])
        rows.append([InlineKeyboardButton(text="🔄 Muddatni uzaytirish", callback_data=f"extend_listing:{listing_id}")])
    elif status in ("deactivated", "expired"):
        rows.append([InlineKeyboardButton(text="▶️ Qayta faollashtirish", callback_data=f"reactivate_listing:{listing_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
