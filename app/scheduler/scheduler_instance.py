from __future__ import annotations

import logging

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)


def create_scheduler(bot: Bot) -> AsyncIOScheduler:
    """Barcha fon vazifalarni ro'yxatdan o'tkazadigan markaziy scheduler.

    Kelajakda yuklama oshsa, bu qatlam Celery + Redis/RabbitMQ broker'ga
    almashtirilishi mumkin — chaqiruvchi kod (main.py) deyarli o'zgarmaydi.
    """
    from app.scheduler.jobs.expire_listings_job import expire_listings_job
    from app.scheduler.jobs.cleanup_job import cleanup_old_logs_job

    scheduler = AsyncIOScheduler(timezone="Asia/Tashkent")

    # Har kuni 00:00 da muddati o'tgan e'lonlarni tekshiradi
    scheduler.add_job(
        expire_listings_job,
        trigger=CronTrigger(hour=0, minute=0),
        kwargs={"bot": bot},
        id="expire_listings_job",
        replace_existing=True,
    )

    # Har hafta eski loglarni tozalaydi
    scheduler.add_job(
        cleanup_old_logs_job,
        trigger=CronTrigger(day_of_week="mon", hour=3, minute=0),
        id="cleanup_old_logs_job",
        replace_existing=True,
    )

    logger.info("Scheduler jobs ro'yxatdan o'tkazildi: %s", [job.id for job in scheduler.get_jobs()])
    return scheduler
