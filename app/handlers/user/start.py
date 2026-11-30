from aiogram import Router
from aiogram.filters import CommandObject, CommandStart, StateFilter
from aiogram.types import Message

from app.core.uow import UnitOfWork
from app.keyboards.questions import questions_keyboard

router = Router(name='user_start')


@router.message(CommandStart(deep_link=True), StateFilter(None))
async def on_start_link(
    message: Message, command: CommandObject, uow: UnitOfWork
) -> None:
    """Регистрирует админа или сотрудника поддержки по одноразовой ссылке."""
    link = command.args
    link_type = await uow.invite_links.check_link(link) if link else None
    if link_type is None:
        await message.answer('Ссылка недействительна или устарела.')
        return

    full_name = message.from_user.full_name
    if link_type == 'admin':
        await uow.admins.add_admin(message.from_user.id, full_name)
    else:
        await uow.supports.add_support(message.from_user.id, full_name)
    await uow.invite_links.delete_link(link)

    await message.answer('Вы успешно добавлены.')


@router.message(CommandStart(), StateFilter(None))
async def on_start(message: Message, uow: UnitOfWork) -> None:
    """Показывает список вопросов FAQ и кнопку «Написать в поддержку»."""
    questions = await uow.questions.get_questions()
    await message.answer(
        'Выберите вопрос:',
        reply_markup=questions_keyboard(questions),
    )
