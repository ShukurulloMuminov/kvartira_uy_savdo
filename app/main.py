from __future__ import annotations

import asyncio
import logging

from app.bot.bot_instance import create_bot, create_dispatcher
from app.bot.handlers.admin import (
    moderation as admin_moderation,
    reports as admin_reports,
    settings as admin_settings,
    statistics as admin_statistics,
    users_management as admin_users,
)
from app.bot.handlers.common import errors as common_errors
from app.bot.handlers.common import subscription as common_subscription
from app.bot.handlers.user import (
    favorites,
    listing_create,
    main_menu,
    my_listings,
    search,
    start,
)
from app.bot.middlewares.auth_middleware import AuthMiddleware
from app.bot.middlewares.ban_middleware import BanMiddleware
from app.bot.middlewares.database_middleware import DatabaseMiddleware
from app.bot.middlewares.logging_middleware import LoggingMiddleware
from app.bot.middlewares.role_middleware import RoleMiddleware
from app.bot.middlewares.subscription_middleware import SubscriptionMiddleware
from app.bot.middlewares.throttling_middleware import ThrottlingMiddleware
from app.config.logging_config import setup_logging
from app.scheduler.scheduler_instance import create_scheduler

logger = logging.getLogger(__name__)


def register_middlewares(dp, bot) -> None:
    """Middleware'lar bog'lanish tartibi MUHIM:

    Logging -> Throttling -> Database -> Auth -> Ban -> Subscription -> Role

    Sabab:
    1. Logging  — eng birinchi, hamma narsani ko'radi.
    2. Throttling — DB'ga urilishdan oldin spamni to'xtatadi.
    3. Database  — keyingi barcha middleware/handler'larga `uow` beradi.
    4. Auth      — foydalanuvchini bazadan topadi/yaratadi (`user` beradi).
    5. Ban       — bloklangan foydalanuvchini shu yerda to'xtatadi.
    6. Subscription — MAJBURIY OBUNA gate'i (faqat `user` borligida ishlaydi).
    7. Role      — .env dagi ADMIN_IDS asosida rolni yangilaydi.
    """
    for observer in (dp.message, dp.callback_query):
        observer.middleware(LoggingMiddleware())
        observer.middleware(ThrottlingMiddleware())
        observer.middleware(DatabaseMiddleware())
        observer.middleware(AuthMiddleware())
        observer.middleware(BanMiddleware())
        observer.middleware(SubscriptionMiddleware(bot))
        observer.middleware(RoleMiddleware())


def register_routers(dp) -> None:
    # Umumiy (obuna tekshiruvi va xatoliklar) — yuqori ustuvorlik
    dp.include_router(common_subscription.router)

    # Foydalanuvchi oqimlari
    dp.include_router(start.router)
    dp.include_router(main_menu.router)
    dp.include_router(search.router)
    dp.include_router(listing_create.router)
    dp.include_router(my_listings.router)
    dp.include_router(favorites.router)

    # Admin oqimlari
    dp.include_router(admin_moderation.router)
    dp.include_router(admin_statistics.router)
    dp.include_router(admin_users.router)
    dp.include_router(admin_reports.router)
    dp.include_router(admin_settings.router)

    # Global error handler eng oxirida
    dp.include_router(common_errors.router)


async def on_startup(bot) -> None:
    logger.info("Bot ishga tushmoqda...")
    me = await bot.get_me()
    logger.info("Bot muvaffaqiyatli ulandi: @%s", me.username)


async def on_shutdown(bot) -> None:
    logger.info("Bot to'xtatilmoqda...")
    await bot.session.close()


async def main() -> None:
    setup_logging()

    bot = create_bot()
    dp = create_dispatcher()

    register_middlewares(dp, bot)
    register_routers(dp)

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    scheduler = create_scheduler(bot)
    scheduler.start()

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.getLogger(__name__).info("Bot to'xtatildi.")
