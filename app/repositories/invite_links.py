import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.tables.models import InviteLink


class InviteLinkRepository:
    """Доступ к одноразовым ссылкам приглашений."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def generate_link(self, type: str) -> str:
        """Создаёт ссылку указанного типа и возвращает её."""
        settings = get_settings()
        link = secrets.token_urlsafe(16)
        self._session.add(
            InviteLink(
                link=link,
                type=type,
                expires_at=datetime.now(UTC).replace(tzinfo=None)
                + timedelta(hours=settings.invite_link_ttl_hours),
            )
        )
        await self._session.flush()
        return link

    async def check_link(self, link: str) -> str | None:
        """Возвращает тип ссылки, если она жива, иначе None."""
        invite = await self._session.get(InviteLink, link)
        if invite is None:
            return None
        # SQLite не хранит таймзону, поэтому сравниваем в naive-времени UTC.
        if invite.expires_at <= datetime.now(UTC).replace(tzinfo=None):
            return None
        return invite.type

    async def delete_link(self, link: str) -> None:
        """Удаляет ссылку после использования."""
        invite = await self._session.get(InviteLink, link)
        if invite is not None:
            await self._session.delete(invite)
            await self._session.flush()

    async def delete_expired(self) -> int:
        """Удаляет просроченные ссылки, возвращает количество."""
        result = await self._session.execute(
            delete(InviteLink).where(
                InviteLink.expires_at <= datetime.now(UTC).replace(tzinfo=None)
            )
        )
        return result.rowcount
