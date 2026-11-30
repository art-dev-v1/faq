# FAQ-бот

Telegram-бот с базой часто задаваемых вопросов и обращением в поддержку.

Пользователь листает готовые ответы кнопками. Если ответа нет — пишет в поддержку,
вопрос уходит всем сотрудникам, ответ возвращается в тот же чат. Всё управление
(вопросы, админы, сотрудники) — из бота, без правки кода и без доступа к серверу.

## Возможности

- Список вопросов с ответами, навигация по кнопкам.
- Обращение в поддержку: вопрос уходит всем сотрудникам, ответ возвращается пользователю.
- Админ-панель: управление вопросами, админами и поддержкой.
- Регистрация админов и сотрудников по одноразовым ссылкам.

## Стек

- Python 3.14, aiogram 3
- SQLAlchemy 2 (async) + SQLite (aiosqlite)
- Alembic для миграций
- pydantic-settings для конфига

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Настройка

Скопируй `.env.example` в `.env` и заполни:

```bash
cp .env.example .env
```

| Переменная | Описание |
|---|---|
| `BOT_TOKEN` | Токен бота от @BotFather |
| `BOOTSTRAP_ADMIN_ID` | Telegram ID первого админа |
| `DEBUG` | `true` для подробных логов |

## Запуск

```bash
.venv/bin/alembic upgrade head
.venv/bin/python main.py
```

При первом запуске в базу добавляется bootstrap-админ, если таблица админов пуста.

## Тесты

```bash
.venv/bin/pytest
```

## Структура

```
app/
  core/          конфиг, логирование, БД, UnitOfWork
  tables/        модели SQLAlchemy
  repositories/  доступ к данным
  handlers/      хендлеры: user, admin, support
  keyboards/     клавиатуры и callback-фабрики
  middlewares/   UnitOfWork, троттлинг, ретрай
  filters/       фильтры ролей
migrations/      миграции Alembic
scripts/         служебные скрипты
main.py          точка входа
```

## Обслуживание

Очистка просроченных ссылок приглашений — `scripts/cleanup_links.py`. Запускается по cron:

```
0 3 * * * cd /path/to/faq && .venv/bin/python -m scripts.cleanup_links >> data/cleanup.log 2>&1
```

## Миграции

```bash
# применить
.venv/bin/alembic upgrade head

# откатить всё
.venv/bin/alembic downgrade base

# создать новую после правки моделей
.venv/bin/alembic revision --autogenerate -m "описание"
```
