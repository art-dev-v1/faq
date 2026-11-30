
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.tables.models import QuestionToSupport


class QuestionToSupportRepository:

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_questions(self) -> list[QuestionToSupport]:
        """Возвращает все вопросы в поддержку."""
        result = await self._session.scalars(select(QuestionToSupport))
        return list(result)

    async def delete_question_by_id(self, id: int) -> bool:
        """Удаляет вопрос по id, возвращает True если запись была."""
        question = await self._session.get(QuestionToSupport, id)
        if question is None:
            return False
        await self._session.delete(question)
        await self._session.flush()
        return True

    async def add_question(self, question: str, user_id: int) -> int | None:
        """Добавляет вопрос в поддержку, возвращает его id или None."""
        question_to_support = QuestionToSupport(question=question, user_id=user_id)
        self._session.add(question_to_support)
        await self._session.flush()
        return question_to_support.id
 