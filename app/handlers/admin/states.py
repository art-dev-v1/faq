from aiogram.fsm.state import State, StatesGroup


class AdminQuestionStates(StatesGroup):
    """Состояния добавления вопроса."""

    waiting_question = State()
    waiting_answer = State()
