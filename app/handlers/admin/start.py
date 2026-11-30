from aiogram import Router
from aiogram.filters import CommandStart, StateFilter
from aiogram.types import Message

from app.filters.roles import IsAdminFilter
from app.keyboards.admin import admin_menu_keyboard

router = Router(name='admin_start')
router.message.filter(IsAdminFilter())


@router.message(CommandStart(), StateFilter(None))
async def on_admin_start(message: Message) -> None:
    """Показывает главное меню админа."""
    await message.answer(
        'Меню администратора:',
        reply_markup=admin_menu_keyboard(),
    )
