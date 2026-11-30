from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery

from app.core.uow import UnitOfWork
from app.filters.roles import IsAdminFilter
from app.keyboards.admin import admin_menu_keyboard
from app.keyboards.callbacks import AdminMenuCallback

router = Router(name='admin_menu')
router.message.filter(IsAdminFilter())
router.callback_query.filter(IsAdminFilter())


@router.callback_query(AdminMenuCallback.filter(), StateFilter(None))
async def on_admin_menu(callback: CallbackQuery, uow: UnitOfWork) -> None:
    """Показывает главное меню админа."""
    await callback.message.edit_text(
        'Меню администратора:',
        reply_markup=admin_menu_keyboard(),
    )
    await callback.answer()
