from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from app.config.settings import settings

logger = logging.getLogger(__name__)

_ALLOWED_STATUSES = {"member", "administrator", "creator"}


class SubscriptionService:
    """Foydalanuvchining homiy kanalga a'zoligini Telegram Bot API orqali tekshiradi.

    Bot HOMIY KANALDA ADMIN bo'lishi shart — aks holda get_chat_member xato qaytaradi.
    """

    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def is_subscribed(self, telegram_id: int) -> bool:
        if not settings.FORCE_SUBSCRIBE_ENABLED:
            return True
        try:
            member = await self.bot.get_chat_member(
                chat_id=settings.SPONSOR_CHANNEL_ID, user_id=telegram_id
            )
        except TelegramAPIError as exc:
            # Fail-safe: xatoni logga yozamiz, lekin foydalanuvchini bloklab qo'yamiz
            # (ya'ni obuna yo'q deb hisoblaymiz) — chunki bu holatda haqiqiy holatni
            # aniqlay olmaymiz va xavfsizroq yo'l — qayta tekshirishga majburlash.
            logger.warning("Obunani tekshirishda xatolik: user=%s err=%s", telegram_id, exc)
            return False

        return member.status in _ALLOWED_STATUSES

    @staticmethod
    def channel_invite_link() -> str:
        return f"https://t.me/{settings.SPONSOR_CHANNEL_USERNAME}"
