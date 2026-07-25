from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from app.bot.keyboards.main_menu_kb import main_menu_kb
from app.database.models.user import User

router = Router(name="start")


# Bu handler HECH QANDAY filtrga (rol, obuna) bog'liq emas — faqat bot
# umuman ishlab turganini va update'lar yetib kelayotganini tekshirish uchun.
@router.message(Command("ping"), flags={"skip_subscription_check": True})
async def cmd_ping(message: Message, user: User) -> None:
    await message.answer(
        f"🏓 Pong!\nSizning telegram_id: {message.from_user.id}\nBazadagi rol: {user.role.value}"
    )


# Bu handler ODATDAGIDEK SubscriptionMiddleware orqali o'tadi (skip flag YO'Q).
# Agar foydalanuvchi obuna bo'lmagan bo'lsa, SubscriptionMiddleware handler'ni
# umuman chaqirmaydi va o'rniga "obuna bo'ling" xabarini o'zi yuboradi.
# Demak, bu funksiya faqat OBUNA BO'LGAN foydalanuvchilar uchun ishlaydi.
@router.message(CommandStart())
async def cmd_start(message: Message, user: User) -> None:
    await message.answer(
        f"Assalomu alaykum, {user.fullname}! 👋\n\n"
        "🏠 <b>Ko'chmas Mulk Bot</b>ga xush kelibsiz.\n"
        "Bu yerda siz kvartira, hovli, yer va boshqa ko'chmas mulk e'lonlarini "
        "joylashtirishingiz va qidirishingiz mumkin.\n\n"
        "Quyidagi menyudan kerakli bo'limni tanlang 👇",
        reply_markup=main_menu_kb(user.role),
    )
