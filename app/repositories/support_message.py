from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.tables.models import SupportMessage


class SupportMessageRepository:
    """Доступ к таблице сообщений поддержки."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_support_message(
        self, support_id: int, message_id: int, question_to_support_id: int
    ) -> bool:
        """Добавляет сообщение поддержки, возвращает False если такое уже есть."""
        existing = await self._session.get(SupportMessage, (support_id, message_id))
        if existing is not None:
            return False
        self._session.add(
            SupportMessage(
                support_id=support_id,
                message_id=message_id,
                question_to_support_id=question_to_support_id,
            )
        )
        await self._session.flush()
        return True

    async def get_support_message(
        self, support_id: int, message_id: int
    ) -> SupportMessage | None:
        """Возвращает сообщение поддержки вместе с вопросом пользователя."""
        result = await self._session.scalars(
            select(SupportMessage)
            .options(joinedload(SupportMessage.question_to_support))
            .where(
                SupportMessage.support_id == support_id,
                SupportMessage.message_id == message_id,
            )
        )
        return result.first()
