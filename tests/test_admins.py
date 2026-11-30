from app.core.uow import UnitOfWork


async def test_add_and_get_admins(uow: UnitOfWork) -> None:
    """Админ добавляется и попадает в список."""
    assert await uow.admins.add_admin(10, 'Иван') is True
    admins = await uow.admins.get_admins()
    assert len(admins) == 1
    assert admins[0].user_id == 10
    assert admins[0].full_name == 'Иван'


async def test_add_admin_twice(uow: UnitOfWork) -> None:
    """Повторное добавление того же админа возвращает False."""
    await uow.admins.add_admin(10, 'Иван')
    assert await uow.admins.add_admin(10, 'Иван') is False


async def test_is_admin(uow: UnitOfWork) -> None:
    """is_admin различает админа и обычного пользователя."""
    await uow.admins.add_admin(10, 'Иван')
    assert await uow.admins.is_admin(10) is True
    assert await uow.admins.is_admin(99) is False


async def test_delete_admin(uow: UnitOfWork) -> None:
    """Удаление админа возвращает True, повторное — False."""
    await uow.admins.add_admin(10, 'Иван')
    assert await uow.admins.delete_admin_by_id(10) is True
    assert await uow.admins.delete_admin_by_id(10) is False
    assert await uow.admins.get_admins() == []


async def test_bootstrap_admin_on_empty_table(uow: UnitOfWork) -> None:
    """Bootstrap-админ добавляется, если таблица пуста."""
    assert await uow.admins.bootstrap_admin(1, 'Bootstrap') is True
    assert await uow.admins.is_admin(1) is True


async def test_bootstrap_admin_skips_non_empty_table(uow: UnitOfWork) -> None:
    """Bootstrap-админ не добавляется, если админы уже есть."""
    await uow.admins.add_admin(10, 'Иван')
    assert await uow.admins.bootstrap_admin(1, 'Bootstrap') is False
    assert await uow.admins.is_admin(1) is False
