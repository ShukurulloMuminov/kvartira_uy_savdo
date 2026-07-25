from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from app.utils.constants import UserRole

BTN_SEARCH = "🏠 KV qidirish"
BTN_ADD = "➕ E'lon berish"
BTN_MY_LISTINGS = "📄 Mening e'lonlarim"
BTN_FAVORITES = "❤️ Saqlanganlar"
BTN_PROFILE = "👤 Profil"
BTN_HELP = "ℹ️ Yordam"

BTN_ADMIN_STATS = "📊 Statistika"
BTN_ADMIN_MODERATION = "📋 Moderatsiya"
BTN_ADMIN_USERS = "👥 Foydalanuvchilar"
BTN_ADMIN_SETTINGS = "⚙️ Sozlamalar"


def main_menu_kb(role: UserRole) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=BTN_SEARCH), KeyboardButton(text=BTN_ADD)],
        [KeyboardButton(text=BTN_MY_LISTINGS), KeyboardButton(text=BTN_FAVORITES)],
        [KeyboardButton(text=BTN_PROFILE), KeyboardButton(text=BTN_HELP)],
    ]
    if role in (UserRole.ADMIN, UserRole.MODERATOR):
        rows.append([KeyboardButton(text=BTN_ADMIN_MODERATION), KeyboardButton(text=BTN_ADMIN_STATS)])
    if role == UserRole.ADMIN:
        rows.append([KeyboardButton(text=BTN_ADMIN_USERS), KeyboardButton(text=BTN_ADMIN_SETTINGS)])

    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)
