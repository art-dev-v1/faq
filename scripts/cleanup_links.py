import asyncio
import logging

from app.core.logging import setup_logging
from app.core.uow import UnitOfWork

logger = logging.getLogger(__name__)


async def main() -> None:
    """Удаляет просроченные ссылки приглашений."""
    async with UnitOfWork() as uow:
        deleted = await uow.invite_links.delete_expired()
    logger.info('Удалено просроченных ссылок: %s', deleted)


if __name__ == '__main__':
    setup_logging()
    asyncio.run(main())
