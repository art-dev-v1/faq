from typing import Any
from unittest.mock import AsyncMock

from aiogram.exceptions import TelegramRetryAfter
from aiogram.types import CallbackQuery, Chat, Message, User

from app.middlewares.retry_after import RetryAfterMiddleware
from app.middlewares.throttling import ThrottlingMiddleware


def _message(user_id: int = 1) -> Message:
    return Message(
        message_id=1,
        date=0,
        chat=Chat(id=user_id, type='private'),
        from_user=User(id=user_id, is_bot=False, first_name='Test'),
        text='привет',
    )


def _callback(user_id: int = 1) -> CallbackQuery:
    return CallbackQuery(
        id='1',
        from_user=User(id=user_id, is_bot=False, first_name='Test'),
        chat_instance='1',
        data='test',
    )


def _data(user_id: int = 1) -> dict[str, Any]:
    return {'event_from_user': User(id=user_id, is_bot=False, first_name='Test')}


async def test_throttling_blocks_second_call() -> None:
    """Второй вызов подряд блокируется."""
    middleware = ThrottlingMiddleware(rate=10.0)
    handler = AsyncMock(return_value='ok')
    callback = _callback()
    object.__setattr__(callback, 'answer', AsyncMock())

    assert await middleware(handler, callback, _data()) == 'ok'
    assert await middleware(handler, callback, _data()) is None
    assert handler.await_count == 1


async def test_throttling_allows_after_delay() -> None:
    """После паузы вызов снова проходит."""
    middleware = ThrottlingMiddleware(rate=0.0)
    handler = AsyncMock(return_value='ok')
    message = _message()

    assert await middleware(handler, message, _data()) == 'ok'
    assert await middleware(handler, message, _data()) == 'ok'
    assert handler.await_count == 2


async def test_retry_after_repeats_handler() -> None:
    """После TelegramRetryAfter хендлер вызывается повторно."""
    middleware = RetryAfterMiddleware()
    handler = AsyncMock(
        side_effect=[
            TelegramRetryAfter(method=None, message='wait', retry_after=0),
            'ok',
        ]
    )

    assert await middleware(handler, _message(), _data()) == 'ok'
    assert handler.await_count == 2


async def test_retry_after_raises_after_max_attempts() -> None:
    """После исчерпания попыток исключение пробрасывается."""
    middleware = RetryAfterMiddleware()
    handler = AsyncMock(
        side_effect=TelegramRetryAfter(method=None, message='wait', retry_after=0)
    )

    try:
        await middleware(handler, _message(), _data())
    except TelegramRetryAfter:
        pass
    else:
        raise AssertionError('ожидалось TelegramRetryAfter')
