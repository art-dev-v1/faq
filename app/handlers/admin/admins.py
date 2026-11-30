from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery

from app.core.uow import UnitOfWork
from app.filters.roles import IsAdminFilter
from app.keyboards.admin import (
    admin_admins_delete_keyboard,
    admin_admins_keyboard,
    admin_admins_list_keyboard,
)
from app.keyboards.callbacks import (
    AdminAdminsAddCallback,
    AdminAdminsCallback,
    AdminAdminsDeleteCallback,
    AdminAdminsListCallback,
    AdminAdminsRemoveCallback,
)

router = Router(name='admin_admins')
router.message.filter(IsAdminFilter())
router.callback_query.filter(IsAdminFilter())


@router.callback_query(AdminAdminsCallback.filter(), StateFilter(None))
async def on_admins_menu(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает меню раздела «Админы»."""
    await callback.message.edit_text('Админы:', reply_markup=admin_admins_keyboard())
    await callback.answer()


@router.callback_query(AdminAdminsListCallback.filter(), StateFilter(None))
async def on_admins_list(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает список админов."""
    admins = await uow.admins.get_admins()
    text = '\n'.join(admin.full_name for admin in admins) or 'Список пуст.'
    await callback.message.edit_text(
        f'Список админов:\n\n{text}',
        reply_markup=admin_admins_list_keyboard(),
    )
    await callback.answer()


@router.callback_query(AdminAdminsAddCallback.filter(), StateFilter(None))
async def on_admins_add(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Генерирует ссылку на добавление админа."""
    link = await uow.invite_links.generate_link('admin')
    bot = await callback.bot.me()
    await callback.message.edit_text(
        f'Ссылка для добавления админа:\n\nhttps://t.me/{bot.username}?start={link}'
    )
    await callback.answer()


@router.callback_query(AdminAdminsDeleteCallback.filter(), StateFilter(None))
async def on_admins_delete_menu(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает список админов для удаления."""
    admins = await uow.admins.get_admins()
    await callback.message.edit_text(
        'Выберите админа для удаления:',
        reply_markup=admin_admins_delete_keyboard(admins),
    )
    await callback.answer()


@router.callback_query(AdminAdminsRemoveCallback.filter(), StateFilter(None))
async def on_admins_remove(
    callback: CallbackQuery, callback_data: AdminAdminsRemoveCallback, uow: UnitOfWork
) -> None:
    """Удаляет админа и показывает обновлённый список."""
    await uow.admins.delete_admin_by_id(callback_data.id)
    admins = await uow.admins.get_admins()
    await callback.message.edit_text(
        'Выберите админа для удаления:',
        reply_markup=admin_admins_delete_keyboard(admins),
    )
    await callback.answer('Админ удалён')
