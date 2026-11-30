from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.keyboards.callbacks import (
    AdminAdminsAddCallback,
    AdminAdminsCallback,
    AdminAdminsDeleteCallback,
    AdminAdminsListCallback,
    AdminAdminsRemoveCallback,
    AdminMenuCallback,
    AdminQuestionAddCallback,
    AdminQuestionDeleteCallback,
    AdminQuestionListCallback,
    AdminQuestionRemoveCallback,
    AdminQuestionViewCallback,
    AdminQuestionsCallback,
    AdminSupportsAddCallback,
    AdminSupportsCallback,
    AdminSupportsDeleteCallback,
    AdminSupportsListCallback,
    AdminSupportsRemoveCallback,
)
from app.tables.models import Admin, Question, Support


def with_back(builder: InlineKeyboardBuilder) -> InlineKeyboardMarkup:
    """Добавляет к клавиатуре кнопку возврата в главное меню админа."""
    builder.button(text='В главное меню', callback_data=AdminMenuCallback())
    builder.adjust(1)
    return builder.as_markup()


def admin_menu_keyboard() -> InlineKeyboardMarkup:
    """Главное меню админа."""
    builder = InlineKeyboardBuilder()
    builder.button(text='Вопросы', callback_data=AdminQuestionsCallback())
    builder.button(text='Админы', callback_data=AdminAdminsCallback())
    builder.button(text='Поддержка', callback_data=AdminSupportsCallback())
    builder.adjust(1)
    return builder.as_markup()

def admin_questions_keyboard() -> InlineKeyboardMarkup:
    """Меню раздела «Вопросы»."""
    builder = InlineKeyboardBuilder()
    builder.button(text='Список вопросов', callback_data=AdminQuestionListCallback())
    builder.button(text='Добавить вопрос', callback_data=AdminQuestionAddCallback())
    builder.button(text='Удалить вопрос', callback_data=AdminQuestionDeleteCallback())
    return with_back(builder)


def admin_question_list_keyboard(questions: list[Question]) -> InlineKeyboardMarkup:
    """Список вопросов для просмотра."""
    builder = InlineKeyboardBuilder()
    for question in questions:
        builder.button(
            text=question.question,
            callback_data=AdminQuestionViewCallback(id=question.id),
        )
    return with_back(builder)


def admin_question_delete_keyboard(questions: list[Question]) -> InlineKeyboardMarkup:
    """Список вопросов для удаления."""
    builder = InlineKeyboardBuilder()
    for question in questions:
        builder.button(
            text=question.question,
            callback_data=AdminQuestionRemoveCallback(id=question.id),
        )
    return with_back(builder)

def admin_question_added_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура после добавления вопроса."""
    builder = InlineKeyboardBuilder()
    builder.button(text='Добавить ещё', callback_data=AdminQuestionAddCallback())
    return with_back(builder)


def admin_question_removed_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура после удаления вопроса."""
    builder = InlineKeyboardBuilder()
    builder.button(text='Удалить ещё', callback_data=AdminQuestionDeleteCallback())
    return with_back(builder)

def admin_admins_keyboard() -> InlineKeyboardMarkup:
    """Меню раздела «Админы»."""
    builder = InlineKeyboardBuilder()
    builder.button(text='Список админов', callback_data=AdminAdminsListCallback())
    builder.button(text='Добавить админа', callback_data=AdminAdminsAddCallback())
    builder.button(text='Удалить админа', callback_data=AdminAdminsDeleteCallback())
    return with_back(builder)


def admin_admins_list_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура под списком админов."""
    builder = InlineKeyboardBuilder()
    return with_back(builder)


def admin_admins_delete_keyboard(admins: list[Admin]) -> InlineKeyboardMarkup:
    """Список админов для удаления."""
    builder = InlineKeyboardBuilder()
    for admin in admins:
        builder.button(
            text=admin.full_name,
            callback_data=AdminAdminsRemoveCallback(id=admin.user_id),
        )
    return with_back(builder)


def admin_supports_keyboard() -> InlineKeyboardMarkup:
    """Меню раздела «Поддержка»."""
    builder = InlineKeyboardBuilder()
    builder.button(text='Список поддержки', callback_data=AdminSupportsListCallback())
    builder.button(text='Добавить в поддержку', callback_data=AdminSupportsAddCallback())
    builder.button(text='Удалить из поддержки', callback_data=AdminSupportsDeleteCallback())
    return with_back(builder)


def admin_supports_list_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура под списком поддержки."""
    builder = InlineKeyboardBuilder()
    return with_back(builder)


def admin_supports_delete_keyboard(supports: list[Support]) -> InlineKeyboardMarkup:
    """Список сотрудников поддержки для удаления."""
    builder = InlineKeyboardBuilder()
    for support in supports:
        builder.button(
            text=support.full_name,
            callback_data=AdminSupportsRemoveCallback(id=support.user_id),
        )
    return with_back(builder)
