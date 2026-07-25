from __future__ import annotations

from aiogram import Router, Bot, F
from aiogram.types import CallbackQuery

from app.bot.keyboards.main_menu_kb import main_menu_kb
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.subscription_service import SubscriptionService
from app.services.user_service import UserService

router = Router(name="subscription")


# skip_subscription_check=True — bu handler AYNAN obuna holatini qayta tekshirish
# uchun mavjud, shuning uchun SubscriptionMiddleware uni to'smasligi kerak.
@router.callback_query(F.data == "check_subscription", flags={"skip_subscription_check": True})
async def check_subscription_callback(callback: CallbackQuery, bot: Bot, user: User, uow: UnitOfWork) -> None:
    subscription_service = SubscriptionService(bot)
    is_subscribed = await subscription_service.is_subscribed(user.telegram_id)

    await UserService(uow).mark_subscription_status(user, is_subscribed)

    if is_subscribed:
        await callback.message.edit_text("✅ Obuna tasdiqlandi! Botdan foydalanishingiz mumkin.")
        await callback.message.answer(
            "Quyidagi menyudan kerakli bo'limni tanlang 👇",
            reply_markup=main_menu_kb(user.role),
        )
    else:
        await callback.answer(
            "❌ Siz hali kanalga a'zo bo'lmagansiz. Iltimos, avval a'zo bo'ling.",
            show_alert=True,
        )
