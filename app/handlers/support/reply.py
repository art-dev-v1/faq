from aiogram import F, Router
from aiogram.types import Message

from app.core.uow import UnitOfWork
from app.filters.roles import IsSupportFilter

router = Router(name='support_reply')
router.message.filter(IsSupportFilter())


@router.message(F.reply_to_message, F.text)
async def on_support_reply(message: Message, uow: UnitOfWork) -> None:
    """Пересылает ответ поддержки пользователю и удаляет вопрос."""
    support_message = await uow.support_messages.get_support_message(
        support_id=message.from_user.id,
        message_id=message.reply_to_message.message_id,
    )
    if support_message is None:
        await message.answer(
            'Не удалось найти вопрос. Ответьте реплаем на сообщение с вопросом.'
        )
        return

    question = support_message.question_to_support
    await message.bot.send_message(
        question.user_id,
        f'Поддержка ответила:\n\n{message.text}',
    )
    await uow.questions_to_support.delete_question_by_id(question.id)
    await message.answer('Ответ отправлен.')

@router.message(F.reply_to_message)
async def on_support_reply_wrong(message: Message, uow: UnitOfWork) -> None:
    """Подсказывает, что ответ поддержки должен быть текстом."""
    await message.answer('Пожалуйста, отправьте ответ текстом.')
