from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.keyboards.callbacks import (
    BackToQuestionsCallback,
    QuestionCallback,
    SupportCallback,
)
from app.tables.models import Question


def questions_keyboard(questions: list[Question]) -> InlineKeyboardMarkup:
    """Клавиатура из списка вопросов и кнопки «Написать в поддержку»."""
    builder = InlineKeyboardBuilder()
    for question in questions:
        builder.button(
            text=question.question,
            callback_data=QuestionCallback(id=question.id),
        )
    builder.adjust(1)
    builder.row(
        InlineKeyboardButton(
            text='Написать в поддержку',
            callback_data=SupportCallback().pack(),
        )
    )
    return builder.as_markup()

def answer_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура под ответом: возврат к списку вопросов."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text='Вернуться к вопросам',
        callback_data=BackToQuestionsCallback(),
    )
    return builder.as_markup()
