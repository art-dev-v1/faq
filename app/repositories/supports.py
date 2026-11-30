from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.tables.models import Support


class SupportRepository:
    """Доступ к таблице сотрудников поддержки."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_supports(self) -> list[Support]:
        """Возвращает всех сотрудников поддержки."""
        result = await self._session.scalars(select(Support))
        return list(result)
    async def is_support(self, id: int) -> bool:
        """Проверяет, является ли пользователь сотрудником поддержки."""
        return await self._session.get(Support, id) is not None

    async def delete_support_by_id(self, id: int) -> bool:
        """Удаляет сотрудника поддержки по telegram id, возвращает True если запись была."""
        support = await self._session.get(Support, id)
        if support is None:
            return False
        await self._session.delete(support)
        await self._session.flush()
        return True

    async def add_support(self, id: int, name: str) -> bool:
        """Добавляет сотрудника поддержки, возвращает False если такой уже есть."""
        if await self._session.get(Support, id) is not None:
            return False
        self._session.add(Support(user_id=id, full_name=name))
        await self._session.flush()
        return True
