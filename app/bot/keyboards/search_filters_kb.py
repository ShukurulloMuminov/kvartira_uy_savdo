from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.utils.constants import CATEGORY_LABELS, DEAL_TYPE_LABELS, PROVINCES, DISTRICTS_BY_PROVINCE


def provinces_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for province in PROVINCES:
        builder.button(text=province, callback_data=f"province:{province}")
    builder.adjust(2)
    return builder.as_markup()


def districts_kb(province: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    districts = DISTRICTS_BY_PROVINCE.get(province, [])
    for d in districts:
        builder.button(text=d, callback_data=f"district:{d}")
    builder.button(text="⏭ O'tkazib yuborish", callback_data="district:skip")
    builder.adjust(2)
    return builder.as_markup()


def category_kb(prefix: str = "category") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, label in CATEGORY_LABELS.items():
        builder.button(text=label, callback_data=f"{prefix}:{key.value}")
    builder.adjust(2)
    return builder.as_markup()


def deal_type_kb(prefix: str = "deal_type") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, label in DEAL_TYPE_LABELS.items():
        builder.button(text=label, callback_data=f"{prefix}:{key.value}")
    builder.adjust(2)
    return builder.as_markup()


def skip_kb(callback_data: str = "skip") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⏭ O'tkazib yuborish", callback_data=callback_data)]]
    )
