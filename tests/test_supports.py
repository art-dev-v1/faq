from app.core.uow import UnitOfWork


async def test_add_and_get_supports(uow: UnitOfWork) -> None:
    """Сотрудник поддержки добавляется и попадает в список."""
    assert await uow.supports.add_support(20, 'Пётр') is True
    supports = await uow.supports.get_supports()
    assert len(supports) == 1
    assert supports[0].user_id == 20
    assert supports[0].full_name == 'Пётр'


async def test_add_support_twice(uow: UnitOfWork) -> None:
    """Повторное добавление возвращает False."""
    await uow.supports.add_support(20, 'Пётр')
    assert await uow.supports.add_support(20, 'Пётр') is False


async def test_is_support(uow: UnitOfWork) -> None:
    """is_support различает сотрудника и обычного пользователя."""
    await uow.supports.add_support(20, 'Пётр')
    assert await uow.supports.is_support(20) is True
    assert await uow.supports.is_support(99) is False


async def test_delete_support(uow: UnitOfWork) -> None:
    """Удаление сотрудника возвращает True, повторное — False."""
    await uow.supports.add_support(20, 'Пётр')
    assert await uow.supports.delete_support_by_id(20) is True
    assert await uow.supports.delete_support_by_id(20) is False
    assert await uow.supports.get_supports() == []
