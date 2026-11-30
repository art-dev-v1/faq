from app.keyboards.admin import (
    admin_admins_keyboard,
    admin_menu_keyboard,
    admin_questions_keyboard,
    admin_supports_keyboard,
)
from app.keyboards.callbacks import (
    AdminAdminsCallback,
    AdminMenuCallback,
    AdminQuestionsCallback,
    AdminSupportsCallback,
    BackToQuestionsCallback,
    QuestionCallback,
    SupportCallback,
)
from app.keyboards.questions import answer_keyboard, questions_keyboard
from app.tables.models import Question


def _callbacks(markup) -> list[str]:
    return [
        button.callback_data for row in markup.inline_keyboard for button in row
    ]


def test_questions_keyboard_has_question_and_support() -> None:
    """Клавиатура содержит кнопки вопросов и кнопку поддержки."""
    questions = [Question(id=1, question='Как дела?', answer='Хорошо')]
    callbacks = _callbacks(questions_keyboard(questions))
    assert QuestionCallback(id=1).pack() in callbacks
    assert SupportCallback().pack() in callbacks


def test_answer_keyboard_has_back() -> None:
    """Под ответом есть кнопка возврата."""
    assert _callbacks(answer_keyboard()) == [BackToQuestionsCallback().pack()]


def test_admin_menu_keyboard() -> None:
    """Главное меню админа содержит три раздела."""
    callbacks = _callbacks(admin_menu_keyboard())
    assert callbacks == [
        AdminQuestionsCallback().pack(),
        AdminAdminsCallback().pack(),
        AdminSupportsCallback().pack(),
    ]


def test_admin_sections_have_back() -> None:
    """В каждом разделе админа есть кнопка возврата в меню."""
    for markup in (
        admin_questions_keyboard(),
        admin_admins_keyboard(),
        admin_supports_keyboard(),
    ):
        assert AdminMenuCallback().pack() in _callbacks(markup)
