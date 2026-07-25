from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message

from app.bot.handlers.admin.permissions import is_admin
from app.bot.keyboards.main_menu_kb import BTN_ADMIN_SETTINGS
from app.config.settings import settings
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.app_settings_service import AppSettingsService
from app.services.moderation_service import ModerationService

router = Router(name="admin_settings")


@router.message(F.text == BTN_ADMIN_SETTINGS)
async def show_settings(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_admin(user):
        return

    app_settings = AppSettingsService(uow)
    lifetime_days = await app_settings.get_listing_lifetime_days()
    max_active = await app_settings.get_max_active_listings()
    force = "✅ Yoqilgan" if settings.FORCE_SUBSCRIBE_ENABLED else "❌ O'chirilgan"

    await message.answer(
        "⚙️ <b>Sozlamalar</b>\n\n"
        f"Homiy kanal: @{settings.SPONSOR_CHANNEL_USERNAME}\n"
        f"Majburiy obuna: {force}\n"
        f"E'lon muddati: <b>{lifetime_days} kun</b>\n"
        f"Bepul limit: <b>{max_active} ta</b> faol e'lon\n\n"
        "🔧 O'zgartirish uchun buyruqlar:\n"
        "<code>/set_lifetime 45</code> — e'lon muddatini 45 kunga o'zgartirish\n"
        "<code>/set_limit 5</code> — bepul limitni 5 taga o'zgartirish\n\n"
        "ℹ️ Homiy kanal va majburiy obunani o'zgartirish uchun hozircha .env "
        "faylini tahrirlab, botni qayta ishga tushirish kerak."
    )


@router.message(F.text.startswith("/set_lifetime"))
async def set_lifetime(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_admin(user):
        return
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit() or int(parts[1]) <= 0:
        await message.answer("❌ Foydalanish: /set_lifetime <musbat son>, masalan: /set_lifetime 45")
        return

    days = int(parts[1])
    await AppSettingsService(uow).set_listing_lifetime_days(days)
    await ModerationService(uow).log_action(user.id, "set_listing_lifetime_days", details=str(days))
    await message.answer(f"✅ E'lon muddati endi <b>{days} kun</b> qilib belgilandi.")


@router.message(F.text.startswith("/set_limit"))
async def set_limit(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_admin(user):
        return
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit() or int(parts[1]) <= 0:
        await message.answer("❌ Foydalanish: /set_limit <musbat son>, masalan: /set_limit 5")
        return

    count = int(parts[1])
    await AppSettingsService(uow).set_max_active_listings(count)
    await ModerationService(uow).log_action(user.id, "set_max_active_listings", details=str(count))
    await message.answer(f"✅ Bepul limit endi <b>{count} ta</b> faol e'lon qilib belgilandi.")


@router.message(F.text == "/logs")
async def show_admin_logs(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_admin(user):
        return
    logs = await ModerationService(uow).recent_logs(limit=15)
    if not logs:
        await message.answer("Loglar mavjud emas.")
        return
    lines = ["📋 <b>So'nggi admin harakatlari</b>\n"]
    for log in logs:
        lines.append(f"[{log.created_at:%Y-%m-%d %H:%M}] admin={log.admin_id} action={log.action} target={log.target_id}")
    await message.answer("\n".join(lines))
