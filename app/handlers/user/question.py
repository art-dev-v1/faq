from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from app.core.uow import UnitOfWork
from app.keyboards.callbacks import BackToQuestionsCallback, QuestionCallback
from app.keyboards.questions import answer_keyboard, questions_keyboard

router = Router(name='user_question')


@router.callback_query(QuestionCallback.filter(), StateFilter(None))
async def on_question(
    callback: CallbackQuery, callback_data: QuestionCallback, uow: UnitOfWork
) -> None:
    """Показывает ответ на выбранный вопрос, редактируя текущее сообщение."""
    question = await uow.questions.get_question_by_id(callback_data.id)
    if question is None:
        await callback.answer('Вопрос не найден', show_alert=True)
        return
    await callback.message.edit_text(question.answer, reply_markup=answer_keyboard())
    await callback.answer()


@router.callback_query(BackToQuestionsCallback.filter())
async def on_back_to_questions(
    callback: CallbackQuery, state: FSMContext, uow: UnitOfWork
) -> None:
    """Возвращает к списку вопросов, редактируя текущее сообщение."""
    await state.clear()
    questions = await uow.questions.get_questions()
    await callback.message.edit_text(
        'Выберите вопрос:',
        reply_markup=questions_keyboard(questions),
    )
    await callback.answer()
