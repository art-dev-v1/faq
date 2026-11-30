from aiogram.filters import BaseFilter
from aiogram.types import TelegramObject

from app.core.uow import UnitOfWork


class IsAdminFilter(BaseFilter):
    """Пропускает только админов."""

    async def __call__(self, event: TelegramObject) -> bool:
        async with UnitOfWork() as uow:
            return await uow.admins.is_admin(event.from_user.id)


class IsSupportFilter(BaseFilter):
    """Пропускает только сотрудников поддержки."""

    async def __call__(self, event: TelegramObject) -> bool:
        async with UnitOfWork() as uow:
            return await uow.supports.is_support(event.from_user.id)
