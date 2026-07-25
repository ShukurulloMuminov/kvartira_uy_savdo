from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import Bot, BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from app.bot.keyboards.subscription_kb import subscription_kb
from app.config.settings import settings
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.subscription_service import SubscriptionService
from app.services.user_service import UserService

# Bu handler flag'lariga ega bo'lgan handler'lar obuna tekshiruvidan ozod qilinadi
# (masalan /start, "✅ Tekshirish" tugmasi, admin komandalari).
SKIP_FLAG = "skip_subscription_check"


class SubscriptionMiddleware(BaseMiddleware):
    """Botning barcha asosiy funksiyalari uchun MAJBURIY OBUNA gate'i.

    AuthMiddleware'dan KEYIN, RoleMiddleware'dan OLDIN ishga tushirilishi kerak.
    """

    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        # aiogram flags orqali oq ro'yxatdagi handler'larni o'tkazib yuboramiz
        if data.get("handler") and data["handler"].flags.get(SKIP_FLAG):
            return await handler(event, data)

        if not settings.FORCE_SUBSCRIBE_ENABLED:
            return await handler(event, data)

        user: User | None = data.get("user")
        if user is None:
            return await handler(event, data)

        uow: UnitOfWork = data["uow"]
        subscription_service = SubscriptionService(self.bot)
        is_subscribed = await subscription_service.is_subscribed(user.telegram_id)

        # Holatni keshlaymiz (statistika va tezlik uchun)
        await UserService(uow).mark_subscription_status(user, is_subscribed)

        if is_subscribed:
            data["is_subscribed"] = True
            return await handler(event, data)

        # Obuna emas — update handler'ga umuman yuborilmaydi
        text = (
            "📢 Botdan foydalanish uchun avval homiy kanalimizga a'zo bo'ling:\n\n"
            f"👉 @{settings.SPONSOR_CHANNEL_USERNAME}\n\n"
            "A'zo bo'lgach, pastdagi \"✅ Tekshirish\" tugmasini bosing."
        )
        keyboard = subscription_kb()

        if isinstance(event, Message):
            await event.answer(text, reply_markup=keyboard)
        elif isinstance(event, CallbackQuery):
            await event.answer("Iltimos, avval kanalga a'zo bo'ling.", show_alert=True)
            if event.message:
                await event.message.answer(text, reply_markup=keyboard)

        return None
