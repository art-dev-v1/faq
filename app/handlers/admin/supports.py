from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery

from app.core.uow import UnitOfWork
from app.filters.roles import IsAdminFilter
from app.keyboards.admin import (
    admin_supports_delete_keyboard,
    admin_supports_keyboard,
    admin_supports_list_keyboard,
)
from app.keyboards.callbacks import (
    AdminSupportsAddCallback,
    AdminSupportsCallback,
    AdminSupportsDeleteCallback,
    AdminSupportsListCallback,
    AdminSupportsRemoveCallback,
)

router = Router(name='admin_supports')
router.message.filter(IsAdminFilter())
router.callback_query.filter(IsAdminFilter())


@router.callback_query(AdminSupportsCallback.filter(), StateFilter(None))
async def on_supports_menu(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает меню раздела «Поддержка»."""
    await callback.message.edit_text(
        'Поддержка:',
        reply_markup=admin_supports_keyboard(),
    )
    await callback.answer()


@router.callback_query(AdminSupportsListCallback.filter(), StateFilter(None))
async def on_supports_list(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает список сотрудников поддержки."""
    supports = await uow.supports.get_supports()
    text = '\n'.join(support.full_name for support in supports) or 'Список пуст.'
    await callback.message.edit_text(
        f'Список поддержки:\n\n{text}',
        reply_markup=admin_supports_list_keyboard(),
    )
    await callback.answer()


@router.callback_query(AdminSupportsAddCallback.filter(), StateFilter(None))
async def on_supports_add(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Генерирует ссылку на добавление сотрудника поддержки."""
    link = await uow.invite_links.generate_link('support')
    bot = await callback.bot.me()
    await callback.message.edit_text(
        f'Ссылка для добавления в поддержку:\n\nhttps://t.me/{bot.username}?start={link}'
    )
    await callback.answer()


@router.callback_query(AdminSupportsDeleteCallback.filter(), StateFilter(None))
async def on_supports_delete_menu(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает список поддержки для удаления."""
    supports = await uow.supports.get_supports()
    await callback.message.edit_text(
        'Выберите сотрудника для удаления:',
        reply_markup=admin_supports_delete_keyboard(supports),
    )
    await callback.answer()


@router.callback_query(AdminSupportsRemoveCallback.filter(), StateFilter(None))
async def on_supports_remove(
    callback: CallbackQuery, callback_data: AdminSupportsRemoveCallback, uow: UnitOfWork
) -> None:
    """Удаляет сотрудника поддержки и показывает обновлённый список."""
    await uow.supports.delete_support_by_id(callback_data.id)
    supports = await uow.supports.get_supports()
    await callback.message.edit_text(
        'Выберите сотрудника для удаления:',
        reply_markup=admin_supports_delete_keyboard(supports),
    )
    await callback.answer('Сотрудник удалён')
