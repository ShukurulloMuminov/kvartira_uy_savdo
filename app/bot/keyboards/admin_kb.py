from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def moderation_kb(listing_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"mod_approve:{listing_id}"),
                InlineKeyboardButton(text="❌ Rad etish", callback_data=f"mod_reject:{listing_id}"),
            ],
            [InlineKeyboardButton(text="⭐️ Premium berish", callback_data=f"mod_premium:{listing_id}")],
        ]
    )


def user_management_kb(user_id: int, is_banned: bool) -> InlineKeyboardMarkup:
    label = "✅ Blokdan chiqarish" if is_banned else "🚫 Bloklash"
    action = "unban" if is_banned else "ban"
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=label, callback_data=f"user_{action}:{user_id}")]]
    )
