from aiogram.fsm.state import State, StatesGroup


class SupportStates(StatesGroup):
    """Состояния диалога с поддержкой."""

    waiting_question = State()
