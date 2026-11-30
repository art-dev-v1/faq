from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session_factory
from app.repositories.admins import AdminRepository
from app.repositories.invite_links import InviteLinkRepository
from app.repositories.questions import QuestionRepository
from app.repositories.questions_to_support import QuestionToSupportRepository
from app.repositories.support_message import SupportMessageRepository
from app.repositories.supports import SupportRepository


class UnitOfWork:
    """Одна транзакция на обработку события: коммит при успехе, откат при ошибке."""

    def __init__(self) -> None:
        self._session: AsyncSession | None = None
        self.admins: AdminRepository
        self.supports: SupportRepository
        self.questions: QuestionRepository
        self.questions_to_support: QuestionToSupportRepository
        self.support_messages: SupportMessageRepository
        self.invite_links: InviteLinkRepository

    async def __aenter__(self) -> 'UnitOfWork':
        self._session = get_session_factory()()
        self.admins = AdminRepository(self._session)
        self.supports = SupportRepository(self._session)
        self.questions = QuestionRepository(self._session)
        self.questions_to_support = QuestionToSupportRepository(self._session)
        self.support_messages = SupportMessageRepository(self._session)
        self.invite_links = InviteLinkRepository(self._session)
        return self
    async def rollback(self) -> None:
        """Откатывает текущую транзакцию."""
        assert self._session is not None
        await self._session.rollback()

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        assert self._session is not None
        try:
            if exc_type is None:
                await self._session.commit()
            else:
                await self._session.rollback()
        finally:
            await self._session.close()
