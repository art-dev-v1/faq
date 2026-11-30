from aiogram.filters.callback_data import CallbackData


class QuestionCallback(CallbackData, prefix='question'):
    """Нажатие на кнопку вопроса из FAQ."""

    id: int


class SupportCallback(CallbackData, prefix='support'):
    """Нажатие на кнопку «Написать в поддержку»."""


class BackToQuestionsCallback(CallbackData, prefix='back_to_questions'):
    """Возврат к списку вопросов."""


class AdminMenuCallback(CallbackData, prefix='admin_menu'):
    """Возврат в главное меню админа."""


class AdminQuestionsCallback(CallbackData, prefix='admin_questions'):
    """Раздел «Вопросы» в меню админа."""


class AdminAdminsCallback(CallbackData, prefix='admin_admins'):
    """Раздел «Админы» в меню админа."""


class AdminSupportsCallback(CallbackData, prefix='admin_supports'):
    """Раздел «Поддержка» в меню админа."""


class AdminQuestionListCallback(CallbackData, prefix='admin_question_list'):
    """Список вопросов в меню админа."""


class AdminQuestionAddCallback(CallbackData, prefix='admin_question_add'):
    """Добавление вопроса."""


class AdminQuestionDeleteCallback(CallbackData, prefix='admin_question_delete'):
    """Удаление вопроса."""


class AdminQuestionViewCallback(CallbackData, prefix='admin_question_view'):
    """Просмотр ответа на вопрос."""

    id: int


class AdminQuestionRemoveCallback(CallbackData, prefix='admin_question_remove'):
    """Удаление конкретного вопроса."""

    id: int


class AdminAdminsListCallback(CallbackData, prefix='admin_admins_list'):
    """Список админов."""


class AdminAdminsAddCallback(CallbackData, prefix='admin_admins_add'):
    """Генерация ссылки на добавление админа."""


class AdminAdminsDeleteCallback(CallbackData, prefix='admin_admins_delete'):
    """Список админов для удаления."""


class AdminAdminsRemoveCallback(CallbackData, prefix='admin_admins_remove'):
    """Удаление конкретного админа."""

    id: int


class AdminSupportsListCallback(CallbackData, prefix='admin_supports_list'):
    """Список сотрудников поддержки."""


class AdminSupportsAddCallback(CallbackData, prefix='admin_supports_add'):
    """Генерация ссылки на добавление сотрудника поддержки."""


class AdminSupportsDeleteCallback(CallbackData, prefix='admin_supports_delete'):
    """Список сотрудников поддержки для удаления."""


class AdminSupportsRemoveCallback(CallbackData, prefix='admin_supports_remove'):
    """Удаление конкретного сотрудника поддержки."""

    id: int
