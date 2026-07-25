from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.utils.constants import CURRENCY_LABELS


def currency_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, label in CURRENCY_LABELS.items():
        builder.button(text=label, callback_data=f"currency:{key.value}")
    builder.adjust(2)
    return builder.as_markup()


def photos_done_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="✅ Rasmlar tugadi, davom etish", callback_data="photos_done")]]
    )


def confirmation_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Joylash", callback_data="listing_confirm")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="listing_cancel")],
        ]
    )


def location_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⏭ Lokatsiyasiz davom etish", callback_data="location_skip")]]
    )
