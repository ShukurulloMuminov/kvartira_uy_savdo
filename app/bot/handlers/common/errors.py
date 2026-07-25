from __future__ import annotations

import logging

from aiogram import Router
from aiogram.types import ErrorEvent

logger = logging.getLogger("bot.errors")
router = Router(name="errors")


@router.errors()
async def global_error_handler(event: ErrorEvent) -> bool:
    """Har qanday kutilmagan xatolikni ushlaydi, adminlarga alert yubormaydi
    (bu vazifani monitoring/alerting tizimi bajaradi), lekin foydalanuvchiga
    do'stona xabar ko'rsatadi va xatoni to'liq logga yozadi."""
    logger.error("Kutilmagan xatolik: %s", event.exception, exc_info=event.exception)

    update = event.update
    try:
        if update.message:
            await update.message.answer(
                "⚠️ Kutilmagan xatolik yuz berdi. Iltimos, birozdan keyin qaytadan urinib ko'ring."
            )
        elif update.callback_query:
            await update.callback_query.answer(
                "⚠️ Xatolik yuz berdi, qaytadan urinib ko'ring.", show_alert=True
            )
    except Exception:
        logger.exception("Error handler ichida ham xatolik yuz berdi")

    return True
