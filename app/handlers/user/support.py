from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.core.uow import UnitOfWork
from app.handlers.user.states import SupportStates
from app.keyboards.callbacks import SupportCallback
from app.keyboards.questions import answer_keyboard

router = Router(name='user_support')


@router.callback_query(SupportCallback.filter(), StateFilter(None))
async def on_support(callback: CallbackQuery, state: FSMContext) -> None:
    """Просит написать вопрос в поддержку."""
    await state.set_state(SupportStates.waiting_question)
    await callback.message.edit_text(
        'Напишите ваш вопрос одним сообщением:',
        reply_markup=answer_keyboard(),
    )
    await callback.answer()


@router.message(SupportStates.waiting_question, F.text)
async def on_support_question(
    message: Message, state: FSMContext, uow: UnitOfWork
) -> None:
    """Сохраняет вопрос в поддержку и рассылает его сотрудникам."""
    question_id = await uow.questions_to_support.add_question(
        question=message.text, user_id=message.from_user.id
    )
    if question_id is None:
        await message.answer('Что-то пошло не так, напишите позже.')
        return

    sent = 0
    for support in await uow.supports.get_supports():
        try:
            sent_message = await message.bot.send_message(
                support.user_id, message.text
            )
        except TelegramAPIError:
            continue
        await uow.support_messages.add_support_message(
            support_id=support.user_id,
            message_id=sent_message.message_id,
            question_to_support_id=question_id,
        )
        sent += 1

    if sent == 0:
        await uow.rollback()
        await message.answer('Что-то пошло не так, напишите позже.')
        return

    await state.clear()
    await message.answer(
        'Ваш вопрос отправлен в поддержку.',
        reply_markup=answer_keyboard(),
    )

 
@router.message(SupportStates.waiting_question)
async def on_support_wrong(message: Message) -> None:
    """Подсказывает, что нужен текст, если пришло что-то другое."""
    await message.answer('Пожалуйста, отправьте вопрос текстом.')
