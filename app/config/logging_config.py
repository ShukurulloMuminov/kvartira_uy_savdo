from __future__ import annotations

import logging
import sys

from app.config.settings import settings


def setup_logging() -> None:
    """Butun ilova uchun bitta markazlashgan logging konfiguratsiyasi."""
    log_format = (
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    )

    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("bot.log", encoding="utf-8"),
        ],
    )

    # Uchinchi tomon kutubxonalarining haddan tashqari ko'p log yozishini kamaytiramiz
    logging.getLogger("aiogram").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("apscheduler").setLevel(logging.WARNING)
