from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message

from app.bot.handlers.admin.permissions import is_moderator_or_admin
from app.database.models.user import User
from app.database.uow import UnitOfWork
from app.services.report_service import ReportService

router = Router(name="admin_reports")


@router.message(F.text == "/reports")
async def show_reports(message: Message, user: User, uow: UnitOfWork) -> None:
    if not is_moderator_or_admin(user):
        return
    reports = await ReportService(uow).list_recent(limit=10)
    if not reports:
        await message.answer("✅ Shikoyatlar yo'q.")
        return

    lines = ["🚩 <b>So'nggi shikoyatlar</b>\n"]
    for r in reports:
        lines.append(f"#{r.id} | E'lon #{r.listing_id} | Sabab: {r.reason[:100]}")
    await message.answer("\n".join(lines))
