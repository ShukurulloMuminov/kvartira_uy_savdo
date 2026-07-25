from __future__ import annotations

import logging

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import InputMediaPhoto, Message

from app.database.models.listing import Listing

logger = logging.getLogger(__name__)


async def send_listing_photos(message: Message, listing: Listing) -> None:
    """E'lonning rasmlarini yuboradi.

    1 ta rasm bo'lsa — oddiy send_photo, 2+ bo'lsa — media group (albom) sifatida.
    Rasm topilmasa yoki Telegram xato qaytarsa (masalan file_id eskirgan bo'lsa),
    jim o'tkazib yuboriladi — bu butun oqimni to'xtatib qo'ymasligi kerak.
    """
    if not listing.photos:
        return

    file_ids = [p.telegram_file_id for p in listing.photos[:10]]

    try:
        if len(file_ids) == 1:
            await message.answer_photo(file_ids[0])
        else:
            media = [InputMediaPhoto(media=fid) for fid in file_ids]
            await message.answer_media_group(media)
    except TelegramBadRequest as exc:
        logger.warning("Rasm yuborishda xato (listing_id=%s): %s", listing.id, exc)
