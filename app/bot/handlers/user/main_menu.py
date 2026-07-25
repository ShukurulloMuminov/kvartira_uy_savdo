from __future__ import annotations

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.keyboards.main_menu_kb import BTN_HELP, BTN_PROFILE, main_menu_kb
from app.bot.states.profile_states import ProfileEdit
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.user_service import UserService

router = Router(name="main_menu")


@router.message(F.text == BTN_HELP)
async def show_help(message: Message) -> None:
    await message.answer(
        "ℹ️ <b>Yordam</b>\n\n"
        "🏠 <b>KV qidirish</b> — filtrlar orqali e'lonlarni qidiring.\n"
        "➕ <b>E'lon berish</b> — o'z mulkingizni bosqichma-bosqich joylashtiring.\n"
        "📄 <b>Mening e'lonlarim</b> — o'z e'lonlaringizni boshqaring.\n"
        "❤️ <b>Saqlanganlar</b> — yoqqan e'lonlarni saqlab qo'ying.\n\n"
        "Savollar bo'lsa: @support_username"
    )


@router.message(F.text == BTN_PROFILE)
async def show_profile(message: Message, user: User, state: FSMContext) -> None:
    phone_text = user.phone or "❗ kiritilmagan"
    await message.answer(
        f"👤 <b>Profil</b>\n\n"
        f"ID: <code>{user.telegram_id}</code>\n"
        f"Ism: {user.fullname}\n"
        f"Username: @{user.username or '—'}\n"
        f"Telefon: {phone_text}\n\n"
        "Telefon raqamingizni yangilash uchun quyida yuboring "
        "(masalan: +998901234567) yoki /cancel bilan bekor qiling."
    )
    await state.set_state(ProfileEdit.waiting_phone)


@router.message(ProfileEdit.waiting_phone, Command("cancel"))
async def cancel_profile_edit(message: Message, user: User, state: FSMContext) -> None:
    await state.clear()
    await message.answer("❌ Bekor qilindi.", reply_markup=main_menu_kb(user.role))


@router.message(ProfileEdit.waiting_phone, F.text)
async def save_phone(message: Message, user: User, state: FSMContext, uow: UnitOfWork) -> None:
    success = await UserService(uow).set_phone(user, message.text)
    if not success:
        await message.answer(
            "❌ Telefon raqam formati noto'g'ri. Masalan: +998901234567\n"
            "Bekor qilish uchun /cancel yuboring."
        )
        return

    await state.clear()
    await message.answer("✅ Telefon raqam saqlandi.", reply_markup=main_menu_kb(user.role))
