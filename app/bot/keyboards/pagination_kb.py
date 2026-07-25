from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def pagination_kb(page: int, total_pages: int, prefix: str) -> InlineKeyboardMarkup:
    buttons = []
    row = []
    if page > 1:
        row.append(InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"{prefix}:page:{page - 1}"))
    row.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="noop"))
    if page < total_pages:
        row.append(InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"{prefix}:page:{page + 1}"))
    buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)
