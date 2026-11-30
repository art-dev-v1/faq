
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.tables.models import Admin


class AdminRepository:
    """Доступ к таблице администраторов."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_admins(self) -> list[Admin]:
        """Возвращает всех админов."""
        result = await self._session.scalars(select(Admin))
        return list(result)
    async def is_admin(self, id: int) -> bool:
        """Проверяет, является ли пользователь админом."""
        return await self._session.get(Admin, id) is not None
    async def bootstrap_admin(self, user_id: int, full_name: str) -> bool:
        """Добавляет админа, если таблица админов пуста."""
        if await self._session.scalar(select(Admin).limit(1)) is not None:
            return False
        self._session.add(Admin(user_id=user_id, full_name=full_name))
        await self._session.flush()
        return True

    async def delete_admin_by_id(self, id: int) -> bool:
        """Удаляет админа по telegram id, возвращает True если запись была."""
        admin = await self._session.get(Admin, id)
        if admin is None:
            return False
        await self._session.delete(admin)
        await self._session.flush()
        return True

    async def add_admin(self, id: int, name: str) -> bool:
        """Добавляет админа, возвращает False если такой уже есть."""
        if await self._session.get(Admin, id) is not None:
            return False
        self._session.add(Admin(user_id=id, full_name=name))
        await self._session.flush()
        return True
