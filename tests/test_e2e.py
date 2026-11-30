"""End-to-end тесты: реальный Dispatcher, реальные роутеры, фейковый Telegram."""

import pytest
from aiogram import Dispatcher
from aiogram.test import BotTestEnvironment, detach_router

from app.core import uow as uow_module
from app.core.uow import UnitOfWork
from app.handlers.admin import admins, menu, questions, start as admin_start, supports
from app.handlers.support import reply
from app.handlers.user import question, start, support
from app.keyboards.callbacks import (
    AdminMenuCallback,
    AdminQuestionAddCallback,
    AdminQuestionDeleteCallback,
    AdminQuestionRemoveCallback,
    AdminQuestionsCallback,
    QuestionCallback,
    SupportCallback,
)
from app.middlewares.uow import UnitOfWorkMiddleware
from app.repositories.admins import AdminRepository
from app.repositories.invite_links import InviteLinkRepository
from app.repositories.questions import QuestionRepository
from app.repositories.questions_to_support import QuestionToSupportRepository
from app.repositories.support_message import SupportMessageRepository
from app.repositories.supports import SupportRepository


@pytest.fixture
def bot_dispatcher(session_factory, monkeypatch) -> Dispatcher:
    """Собирает диспетчер с реальными роутерами на тестовой БД."""
    monkeypatch.setattr(uow_module, 'get_session_factory', lambda: session_factory)

    dp = Dispatcher()
    dp.message.middleware(UnitOfWorkMiddleware())
    dp.callback_query.middleware(UnitOfWorkMiddleware())

    for router in (
        admin_start.router,
        start.router,
        question.router,
        support.router,
        menu.router,
        questions.router,
        admins.router,
        supports.router,
        reply.router,
    ):
        detach_router(router)
        dp.include_router(router)
    return dp


async def _fresh(uow: UnitOfWork) -> None:
    """Переоткрывает сессию, чтобы увидеть коммиты из хендлеров."""
    await uow._session.close()
    uow._session = uow_module.get_session_factory()()
    uow.admins = AdminRepository(uow._session)
    uow.supports = SupportRepository(uow._session)
    uow.questions = QuestionRepository(uow._session)
    uow.questions_to_support = QuestionToSupportRepository(uow._session)
    uow.support_messages = SupportMessageRepository(uow._session)
    uow.invite_links = InviteLinkRepository(uow._session)


async def _seed_question(uow: UnitOfWork, text: str, answer: str) -> int:
    await uow.questions.add_question(text, answer)
    await uow._session.commit()
    questions = await uow.questions.get_questions()
    return questions[-1].id


async def _last_text(bot_env: BotTestEnvironment, chat) -> str:
    message = await bot_env.wait_for_message_in(chat)
    return message[chat.id].text or ''


async def test_start_shows_questions(
    bot_env: BotTestEnvironment, uow: UnitOfWork
) -> None:
    """Команда /start показывает список вопросов."""
    await _seed_question(uow, 'Как дела?', 'Хорошо')

    user = bot_env.add_user(first_name='Вася')
    chat = bot_env.add_private_chat(user)
    await user.send('/start')

    assert 'Выберите вопрос' in await _last_text(bot_env, chat)


async def test_question_click_shows_answer(
    bot_env: BotTestEnvironment, uow: UnitOfWork
) -> None:
    """Нажатие на вопрос показывает ответ."""
    await _seed_question(uow, 'Как дела?', 'Хорошо')

    user = bot_env.add_user(first_name='Вася')
    chat = bot_env.add_private_chat(user)
    await user.send('/start')
    await user.click(QuestionCallback(id=1).pack())

    assert 'Хорошо' in await _last_text(bot_env, chat)


async def test_support_flow_creates_question(
    bot_env: BotTestEnvironment, uow: UnitOfWork
) -> None:
    """Кнопка поддержки переводит в состояние и сохраняет вопрос."""
    support_user = bot_env.add_user(first_name='Поддержка')
    bot_env.add_private_chat(support_user)
    await uow.supports.add_support(support_user.user.id, 'Поддержка')
    await uow._session.commit()

    user = bot_env.add_user(first_name='Вася')
    bot_env.add_private_chat(user)
    await user.send('/start')
    await user.click(SupportCallback().pack())
    await user.send('У меня проблема')

    await _fresh(uow)
    questions = await uow.questions_to_support.get_questions()
    assert len(questions) == 1
    assert questions[0].question == 'У меня проблема'


async def test_support_reply_reaches_user(
    bot_env: BotTestEnvironment, uow: UnitOfWork
) -> None:
    """Ответ поддержки реплаем доходит до пользователя и удаляет вопрос."""
    support_user = bot_env.add_user(first_name='Поддержка')
    bot_env.add_private_chat(support_user)
    await uow.supports.add_support(support_user.user.id, 'Поддержка')
    await uow._session.commit()

    user = bot_env.add_user(first_name='Вася')
    user_chat = bot_env.add_private_chat(user)
    await user.send('/start')
    await user.click(SupportCallback().pack())
    await user.send('У меня проблема')

    await _fresh(uow)
    question = (await uow.questions_to_support.get_questions())[0]
    await uow.support_messages.add_support_message(
        support_user.user.id, 1, question.id
    )
    await uow._session.commit()

    await support_user.reply(1, 'Мы разбираемся')

    assert 'Поддержка ответила' in await _last_text(bot_env, user_chat)
    await _fresh(uow)
    assert await uow.questions_to_support.get_questions() == []


async def test_admin_menu_requires_admin(
    bot_env: BotTestEnvironment, uow: UnitOfWork
) -> None:
    """Обычный пользователь не получает доступ к меню админа."""
    user = bot_env.add_user(first_name='Вася')
    chat = bot_env.add_private_chat(user)
    await user.send('/start')

    assert 'Выберите вопрос' in await _last_text(bot_env, chat)


async def test_admin_adds_question(
    bot_env: BotTestEnvironment, uow: UnitOfWork
) -> None:
    """Админ добавляет вопрос через меню и машину состояний."""
    admin = bot_env.add_user(first_name='Админ')
    bot_env.add_private_chat(admin)
    await uow.admins.add_admin(admin.user.id, 'Админ')
    await uow._session.commit()

    await admin.send('/start')
    await admin.click(AdminQuestionsCallback().pack())
    await admin.click(AdminQuestionAddCallback().pack())
    await admin.send('Новый вопрос')
    await admin.send('Новый ответ')

    await _fresh(uow)
    questions = await uow.questions.get_questions()
    assert len(questions) == 1
    assert questions[0].question == 'Новый вопрос'
    assert questions[0].answer == 'Новый ответ'


async def test_admin_deletes_question(
    bot_env: BotTestEnvironment, uow: UnitOfWork
) -> None:
    """Админ удаляет вопрос через меню."""
    admin = bot_env.add_user(first_name='Админ')
    bot_env.add_private_chat(admin)
    await uow.admins.add_admin(admin.user.id, 'Админ')
    await uow._session.commit()
    await _seed_question(uow, 'Старый вопрос', 'Старый ответ')

    await admin.send('/start')
    await admin.click(AdminQuestionsCallback().pack())
    await admin.click(AdminQuestionDeleteCallback().pack())
    await admin.click(AdminQuestionRemoveCallback(id=1).pack())

    await _fresh(uow)
    assert await uow.questions.get_questions() == []


async def test_invite_link_registers_support(
    bot_env: BotTestEnvironment, uow: UnitOfWork
) -> None:
    """Переход по ссылке добавляет сотрудника поддержки."""
    link = await uow.invite_links.generate_link('support')
    await uow._session.commit()

    user = bot_env.add_user(first_name='Новый')
    bot_env.add_private_chat(user)
    await user.send(f'/start {link}')

    await _fresh(uow)
    assert await uow.supports.is_support(user.user.id) is True
    assert await uow.invite_links.check_link(link) is None
