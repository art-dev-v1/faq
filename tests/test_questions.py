from app.core.uow import UnitOfWork


async def test_add_and_get_questions(uow: UnitOfWork) -> None:
    """Вопрос добавляется и попадает в список."""
    assert await uow.questions.add_question('Как дела?', 'Хорошо') is True
    questions = await uow.questions.get_questions()
    assert len(questions) == 1
    assert questions[0].question == 'Как дела?'
    assert questions[0].answer == 'Хорошо'


async def test_get_question_by_id(uow: UnitOfWork) -> None:
    """Вопрос находится по id, отсутствующий — None."""
    await uow.questions.add_question('Как дела?', 'Хорошо')
    question = await uow.questions.get_question_by_id(1)
    assert question is not None
    assert question.answer == 'Хорошо'
    assert await uow.questions.get_question_by_id(999) is None


async def test_delete_question(uow: UnitOfWork) -> None:
    """Удаление вопроса возвращает True, повторное — False."""
    await uow.questions.add_question('Как дела?', 'Хорошо')
    assert await uow.questions.delete_question_by_id(1) is True
    assert await uow.questions.delete_question_by_id(1) is False
    assert await uow.questions.get_questions() == []
