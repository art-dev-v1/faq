
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.tables.models import Question


class QuestionRepository:

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_questions(self) -> list[Question]:
        """Возвращает все вопросы FAQ."""
        result = await self._session.scalars(select(Question))
        return list(result)
    async def get_question_by_id(self, id: int) -> Question | None:
        """Возвращает вопрос по id или None."""
        return await self._session.get(Question, id)

    async def delete_question_by_id(self, id: int) -> bool:
        """Удаляет вопрос по id, возвращает True если запись была."""
        question = await self._session.get(Question, id)
        if question is None:
            return False
        await self._session.delete(question)
        await self._session.flush()
        return True

    async def add_question(self, question: str, answer: str) -> bool:
        """Добавляет вопрос с ответом, возвращает True."""
        self._session.add(Question(question=question, answer=answer))
        await self._session.flush()
        return True
