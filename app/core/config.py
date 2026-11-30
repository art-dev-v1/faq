from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Настройки приложения, читаются из окружения и .env."""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / '.env',
        env_file_encoding='utf-8',
        extra='ignore',
    )

    bot_token: str
    # Временный админ, который кладётся в БД при первом запуске.
    # Он же перепрошивает свой id на настоящий через /setadmin.
    bootstrap_admin_id: int

    database_path: Path = BASE_DIR / 'data' / 'faq.db'
    invite_link_ttl_hours: int = 24
    debug: bool = False

    @property
    def database_url(self) -> str:
        """DSN для SQLAlchemy поверх файла SQLite."""
        return f'sqlite+aiosqlite:///{self.database_path}'


@lru_cache
def get_settings() -> Settings:
    """Возвращает единственный экземпляр настроек."""
    return Settings()
