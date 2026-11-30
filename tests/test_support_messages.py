from app.core.uow import UnitOfWork


async def test_add_and_get_support_message(uow: UnitOfWork) -> None:
    """Сообщение поддержки сохраняется и находится вместе с вопросом."""
    question_id = await uow.questions_to_support.add_question('Помогите', 30)
    assert await uow.support_messages.add_support_message(20, 500, question_id) is True

    message = await uow.support_messages.get_support_message(20, 500)
    assert message is not None
    assert message.question_to_support.user_id == 30
    assert message.question_to_support.question == 'Помогите'


async def test_add_support_message_twice(uow: UnitOfWork) -> None:
    """Повторное добавление той же пары возвращает False."""
    question_id = await uow.questions_to_support.add_question('Помогите', 30)
    await uow.support_messages.add_support_message(20, 500, question_id)
    assert await uow.support_messages.add_support_message(20, 500, question_id) is False


async def test_get_missing_support_message(uow: UnitOfWork) -> None:
    """Отсутствующее сообщение возвращает None."""
    assert await uow.support_messages.get_support_message(20, 999) is None


async def test_question_delete_cascades_messages(uow: UnitOfWork) -> None:
    """Удаление вопроса удаляет связанные сообщения поддержки."""
    question_id = await uow.questions_to_support.add_question('Помогите', 30)
    await uow.support_messages.add_support_message(20, 500, question_id)
    await uow.support_messages.add_support_message(21, 501, question_id)

    await uow.questions_to_support.delete_question_by_id(question_id)

    assert await uow.support_messages.get_support_message(20, 500) is None
    assert await uow.support_messages.get_support_message(21, 501) is None
