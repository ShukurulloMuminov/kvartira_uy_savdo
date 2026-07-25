from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery


class IsSubscribed(BaseFilter):
    """SubscriptionMiddleware natijasini state orqali tekshiruvchi qo'shimcha filtr."""

    async def __call__(self, event: Message | CallbackQuery, is_subscribed: bool = True) -> bool:
        return is_subscribed
