from __future__ import annotations

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message

from app.bot.handlers.admin.permissions import is_admin
from app.bot.keyboards.admin_kb import user_management_kb
from app.bot.keyboards.main_menu_kb import BTN_ADMIN_USERS
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.moderation_service import ModerationService
from app.services.user_service import UserService

router = Router(name="admin_users")


def _format_user_card(target: User) -> str:
    return (
        f"👤 {target.fullname} (@{target.username or '-'})\n"
        f"Telegram ID: <code>{target.telegram_id}</code>\n"
        f"Rol: {target.role.value}\n"
        f"Bloklangan: {'Ha' if target.is_banned else 'Yo`q'}"
    )


@router.message(F.text == BTN_ADMIN_USERS)
async def users_menu(message: Message, user: User) -> None:
    if not is_admin(user):
        return
    await message.answer(
        "👥 <b>Foydalanuvchilar boshqaruvi</b>\n\n"
        "Qidirish uchun quyidagilardan birini yuboring:\n"
        "• <code>/user 7923023799</code> — Telegram ID bo'yicha aniq qidirish "
        "(bu ID Profil bo'limida yoki /ping orqali ko'rinadi)\n"
        "• <code>/finduser Shukurullo</code> — ism yoki username bo'yicha qidirish\n"
        "• <code>/finduser @username</code> — username bo'yicha qidirish"
    )


@router.message(F.text.startswith("/user "))
async def find_user_by_id(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_admin(user):
        return
    try:
        telegram_id = int(message.text.split(" ", 1)[1].strip())
    except (IndexError, ValueError):
        await message.answer("❌ Foydalanish: /user <Telegram ID>, masalan: /user 7923023799")
        return

    target = await uow.users.get_by_telegram_id(telegram_id)
    if not target:
        await message.answer(
            f"❌ Telegram ID <code>{telegram_id}</code> bilan foydalanuvchi topilmadi.\n"
            "Iltimos ID to'g'riligini tekshiring (Profil bo'limida yoki /ping orqali ko'rish mumkin), "
            "yoki /finduser bilan ism/username bo'yicha qidirib ko'ring."
        )
        return

    await message.answer(
        _format_user_card(target),
        reply_markup=user_management_kb(target.id, target.is_banned),
    )


@router.message(F.text.startswith("/finduser"))
async def find_user_by_text(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_admin(user):
        return

    parts = message.text.split(" ", 1)
    if len(parts) < 2 or not parts[1].strip():
        await message.answer("❌ Foydalanish: /finduser <ism yoki username>")
        return

    query = parts[1].strip().lstrip("@")
    results = await uow.users.search(query, limit=10)

    if not results:
        await message.answer(f"😕 \"{query}\" bo'yicha hech kim topilmadi.")
        return

    await message.answer(f"🔍 \"{query}\" bo'yicha {len(results)} ta natija topildi:")
    for target in results:
        await message.answer(
            _format_user_card(target),
            reply_markup=user_management_kb(target.id, target.is_banned),
        )


@router.callback_query(F.data.startswith("user_ban:"))
async def ban_user(callback: CallbackQuery, user: User, uow: UnitOfWork) -> None:
    if not is_admin(user):
        await callback.answer("❌ Ruxsat yo'q.", show_alert=True)
        return
    target_id = int(callback.data.split(":", 1)[1])
    target = await UserService(uow).ban_user(target_id)
    if not target:
        await callback.answer("❌ Foydalanuvchi topilmadi.", show_alert=True)
        return
    await ModerationService(uow).log_action(user.id, "ban_user", target_id=target_id)
    await callback.answer("🚫 Bloklandi.")
    await callback.message.edit_text(f"🚫 Foydalanuvchi (telegram_id: {target.telegram_id}) bloklandi.")


@router.callback_query(F.data.startswith("user_unban:"))
async def unban_user(callback: CallbackQuery, user: User, uow: UnitOfWork) -> None:
    if not is_admin(user):
        await callback.answer("❌ Ruxsat yo'q.", show_alert=True)
        return
    target_id = int(callback.data.split(":", 1)[1])
    target = await UserService(uow).unban_user(target_id)
    if not target:
        await callback.answer("❌ Foydalanuvchi topilmadi.", show_alert=True)
        return
    await ModerationService(uow).log_action(user.id, "unban_user", target_id=target_id)
    await callback.answer("✅ Blokdan chiqarildi.")
    await callback.message.edit_text(f"✅ Foydalanuvchi (telegram_id: {target.telegram_id}) blokdan chiqarildi.")
