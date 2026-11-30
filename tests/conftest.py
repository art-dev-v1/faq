import os
from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

os.environ.setdefault('BOT_TOKEN', '123456789:TEST')
os.environ.setdefault('BOOTSTRAP_ADMIN_ID', '1')

from app.core import uow as uow_module  # noqa: E402
from app.core.uow import UnitOfWork  # noqa: E402
from app.tables.models import Base  # noqa: E402


@pytest_asyncio.fixture
async def session_factory(
    tmp_path,
) -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    """Создаёт движок на временном файле SQLite и таблицы."""
    engine = create_async_engine(f'sqlite+aiosqlite:///{tmp_path / "test.db"}')

    @event.listens_for(engine.sync_engine, 'connect')
    def _fk(dbapi_connection, _record):
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
    yield factory
    await engine.dispose()


@pytest_asyncio.fixture
async def uow(
    session_factory: async_sessionmaker[AsyncSession], monkeypatch: pytest.MonkeyPatch
) -> AsyncIterator[UnitOfWork]:
    """Отдаёт UnitOfWork на тестовой БД."""
    monkeypatch.setattr(uow_module, 'get_session_factory', lambda: session_factory)
    async with UnitOfWork() as unit:
        yield unit
