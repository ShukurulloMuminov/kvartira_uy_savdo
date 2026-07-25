from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete

from app.database.engine import async_session_factory
from app.database.models.admin_log import AdminLog
from app.database.models.view import View

logger = logging.getLogger(__name__)

RETENTION_DAYS = 180


async def cleanup_old_logs_job() -> None:
    """Haftalik ishlaydi: eski AdminLog va View yozuvlarini tozalab, jadvallarni yengil saqlaydi."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=RETENTION_DAYS)

    async with async_session_factory() as session:
        await session.execute(delete(AdminLog).where(AdminLog.created_at < cutoff))
        await session.execute(delete(View).where(View.viewed_at < cutoff))
        await session.commit()

    logger.info("Eski loglar tozalandi (cutoff=%s)", cutoff)
