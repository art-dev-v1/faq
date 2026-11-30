import asyncio
import logging

from aiogram import Bot, Dispatcher

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.core.uow import UnitOfWork
from app.handlers.admin import admins, menu, questions, start as admin_start, supports
from app.handlers.support import reply
from app.handlers.user import question, start, support
from app.middlewares.retry_after import RetryAfterMiddleware
from app.middlewares.throttling import ThrottlingMiddleware
from app.middlewares.uow import UnitOfWorkMiddleware

logger = logging.getLogger(__name__)


async def bootstrap_admin() -> None:
    """Добавляет bootstrap-админа, если админов ещё нет."""
    settings = get_settings()
    async with UnitOfWork() as uow:
        created = await uow.admins.bootstrap_admin(
            settings.bootstrap_admin_id, 'Bootstrap Admin'
        )
    if created:
        logger.info('Bootstrap-админ добавлен: %s', settings.bootstrap_admin_id)


def build_dispatcher() -> Dispatcher:
    """Собирает диспетчер с роутерами и middleware."""
    dp = Dispatcher()

    dp.message.middleware(UnitOfWorkMiddleware())
    dp.callback_query.middleware(UnitOfWorkMiddleware())
    dp.message.middleware(ThrottlingMiddleware())
    dp.callback_query.middleware(ThrottlingMiddleware())
    dp.message.middleware(RetryAfterMiddleware())
    dp.callback_query.middleware(RetryAfterMiddleware())

    dp.include_router(admin_start.router)
    dp.include_router(start.router)
    dp.include_router(question.router)
    dp.include_router(support.router)
    dp.include_router(menu.router)
    dp.include_router(questions.router)
    dp.include_router(admins.router)
    dp.include_router(supports.router)
    dp.include_router(reply.router)
    return dp


async def main() -> None:
    """Запускает бота в режиме polling."""
    setup_logging()
    settings = get_settings()
    await bootstrap_admin()

    bot = Bot(settings.bot_token)
    dp = build_dispatcher()
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
