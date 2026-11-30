from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.core.uow import UnitOfWork
from app.filters.roles import IsAdminFilter
from app.handlers.admin.states import AdminQuestionStates
from app.keyboards.admin import (
    admin_question_added_keyboard,
    admin_question_delete_keyboard,
    admin_question_list_keyboard,
    admin_question_removed_keyboard,
    admin_questions_keyboard,
    with_back,
)
from app.keyboards.callbacks import (
    AdminQuestionAddCallback,
    AdminQuestionDeleteCallback,
    AdminQuestionListCallback,
    AdminQuestionRemoveCallback,
    AdminQuestionViewCallback,
    AdminQuestionsCallback,
)

router = Router(name='admin_questions')
router.message.filter(IsAdminFilter())
router.callback_query.filter(IsAdminFilter())


@router.callback_query(AdminQuestionsCallback.filter(), StateFilter(None))
async def on_questions_menu(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает меню раздела «Вопросы»."""
    await callback.message.edit_text(
        'Вопросы:',
        reply_markup=admin_questions_keyboard(),
    )
    await callback.answer()


@router.callback_query(AdminQuestionListCallback.filter(), StateFilter(None))
async def on_question_list(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает список вопросов."""
    questions = await uow.questions.get_questions()
    await callback.message.edit_text(
        'Выберите вопрос:',
        reply_markup=admin_question_list_keyboard(questions),
    )
    await callback.answer()


@router.callback_query(AdminQuestionViewCallback.filter(), StateFilter(None))
async def on_question_view(
    callback: CallbackQuery, callback_data: AdminQuestionViewCallback, uow: UnitOfWork
) -> None:
    """Показывает ответ на вопрос."""
    question = await uow.questions.get_question_by_id(callback_data.id)
    if question is None:
        await callback.answer('Вопрос не найден', show_alert=True)
        return
    builder = InlineKeyboardBuilder()
    await callback.message.edit_text(
        question.answer,
        reply_markup=with_back(builder),
    )
    await callback.answer()


@router.callback_query(AdminQuestionDeleteCallback.filter(), StateFilter(None))
async def on_question_delete_menu(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает список вопросов для удаления."""
    questions = await uow.questions.get_questions()
    await callback.message.edit_text(
        'Выберите вопрос для удаления:',
        reply_markup=admin_question_delete_keyboard(questions),
    )
    await callback.answer()


@router.callback_query(AdminQuestionRemoveCallback.filter(), StateFilter(None))
async def on_question_remove(
    callback: CallbackQuery, callback_data: AdminQuestionRemoveCallback, uow: UnitOfWork
) -> None:
    """Удаляет вопрос и показывает обновлённый список."""
    await uow.questions.delete_question_by_id(callback_data.id)
    await callback.message.edit_text(
        'Вопрос удалён.',
        reply_markup=admin_question_removed_keyboard(),
    )
    await callback.answer()


@router.callback_query(AdminQuestionAddCallback.filter(), StateFilter(None))
async def on_question_add(
    callback: CallbackQuery, state: FSMContext, uow: UnitOfWork
) -> None:
    """Просит ввести текст вопроса."""
    await state.set_state(AdminQuestionStates.waiting_question)
    builder = InlineKeyboardBuilder()
    await callback.message.edit_text(
        'Введите текст вопроса:',
        reply_markup=with_back(builder),
    )
    await callback.answer()


@router.message(AdminQuestionStates.waiting_question, F.text)
async def on_question_text(message: Message, state: FSMContext) -> None:
    """Запоминает вопрос и просит ввести ответ."""
    await state.update_data(question=message.text)
    await state.set_state(AdminQuestionStates.waiting_answer)
    await message.answer('Введите ответ на вопрос:')


@router.message(AdminQuestionStates.waiting_answer, F.text)
async def on_answer_text(
    message: Message, state: FSMContext, uow: UnitOfWork
) -> None:
    """Сохраняет вопрос с ответом и выходит из состояния."""
    data = await state.get_data()
    await uow.questions.add_question(question=data['question'], answer=message.text)
    await state.clear()
    await message.answer('Вопрос добавлен.', reply_markup=admin_question_added_keyboard())


@router.message(
    StateFilter(
        AdminQuestionStates.waiting_question,
        AdminQuestionStates.waiting_answer,
    )
)
async def on_question_wrong(message: Message) -> None:
    """Подсказывает, что нужен текст."""
    await message.answer('Пожалуйста, отправьте текст.')
