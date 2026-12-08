from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Munnin"
    database_url: str = "sqlite:///./munnin.db"
    cors_origins: str = "http://localhost:3000,http://localhost:5173"
    holiday_country_code: str = "ES"
    holiday_region_code: str | None = None
    telegram_bot_token: str | None = None
    telegram_allowed_chat_id: int | None = None
    notification_hour: str = "09:30"
    timezone: str = "Europe/Madrid"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def notification_hour_value(self) -> int:
        return int(self.notification_hour.split(":", 1)[0])

    @property
    def notification_minute(self) -> int:
        return int(self.notification_hour.split(":", 1)[1])


@lru_cache
def get_settings() -> Settings:
    return Settings()
