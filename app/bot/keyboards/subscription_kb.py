from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from app.services.subscription_service import SubscriptionService


def subscription_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔗 Kanalga o'tish", url=SubscriptionService.channel_invite_link())],
            [InlineKeyboardButton(text="✅ A'zo bo'ldim, tekshirish", callback_data="check_subscription")],
        ]
    )
