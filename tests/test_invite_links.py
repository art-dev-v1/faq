from datetime import UTC, datetime, timedelta

from app.core.uow import UnitOfWork
from app.tables.models import InviteLink


async def test_generate_and_check_link(uow: UnitOfWork) -> None:
    """Сгенерированная ссылка возвращает свой тип."""
    link = await uow.invite_links.generate_link('admin')
    assert await uow.invite_links.check_link(link) == 'admin'


async def test_check_unknown_link(uow: UnitOfWork) -> None:
    """Неизвестная ссылка возвращает None."""
    assert await uow.invite_links.check_link('нет-такой') is None


async def test_check_expired_link(uow: UnitOfWork) -> None:
    """Просроченная ссылка возвращает None."""
    link = await uow.invite_links.generate_link('support')
    invite = await uow._session.get(InviteLink, link)
    invite.expires_at = datetime.now(UTC).replace(tzinfo=None) - timedelta(hours=1)
    await uow._session.flush()
    assert await uow.invite_links.check_link(link) is None


async def test_delete_link(uow: UnitOfWork) -> None:
    """Удалённая ссылка больше не проходит проверку."""
    link = await uow.invite_links.generate_link('admin')
    await uow.invite_links.delete_link(link)
    assert await uow.invite_links.check_link(link) is None


async def test_delete_expired(uow: UnitOfWork) -> None:
    """delete_expired удаляет только просроченные ссылки."""
    alive = await uow.invite_links.generate_link('admin')
    dead = await uow.invite_links.generate_link('support')
    invite = await uow._session.get(InviteLink, dead)
    invite.expires_at = datetime.now(UTC).replace(tzinfo=None) - timedelta(hours=1)
    await uow._session.flush()

    await uow.invite_links.delete_expired()

    assert await uow.invite_links.check_link(alive) == 'admin'
    assert await uow.invite_links.check_link(dead) is None
