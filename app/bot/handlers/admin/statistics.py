from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message

from app.bot.handlers.admin.permissions import is_moderator_or_admin
from app.bot.keyboards.main_menu_kb import BTN_ADMIN_STATS
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.statistics_service import StatisticsService

router = Router(name="admin_statistics")


@router.message(F.text == BTN_ADMIN_STATS)
async def show_statistics(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_moderator_or_admin(user):
        return
    stats = await StatisticsService(uow).get_dashboard()
    await message.answer(
        "📊 <b>Statistika</b>\n\n"
        f"👥 Jami foydalanuvchilar: {stats['total_users']}\n"
        f"🚫 Bloklangan: {stats['banned_users']}\n\n"
        f"🏠 Jami e'lonlar: {stats['total_listings']}\n"
        f"✅ Faol: {stats['active_listings']}\n"
        f"⏳ Moderatsiyada: {stats['pending_listings']}\n"
        f"⌛ Muddati tugagan: {stats['expired_listings']}"
    )
