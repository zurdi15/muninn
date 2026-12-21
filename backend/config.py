from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Muninn"
    database_url: str = "sqlite:///./muninn.db"
    cors_origins: str = "http://localhost:3000,http://localhost:5173"
    holiday_country_code: str = "ES"
    holiday_region_code: str | None = None
    # Notifications go to a Bifrost hub with a producer token; empty = no notifications
    bifrost_url: str | None = None
    bifrost_notify_token: str | None = None
    notification_hour: str = "09:30"
    timezone: str = "Europe/Madrid"
    oidc_issuer: str | None = None
    oidc_client_id: str | None = None
    oidc_client_secret: str | None = None
    session_secret: str | None = None
    public_url: str | None = None
    # where logging out sends the browser to end the provider's session too
    oidc_logout_url: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @model_validator(mode="after")
    def check_auth_settings(self) -> "Settings":
        """Fail at startup rather than run half-configured."""
        if self.oidc_issuer:
            required = ("oidc_client_id", "oidc_client_secret", "session_secret", "public_url")
            missing = [name.upper() for name in required if not getattr(self, name)]
            if missing:
                raise ValueError(f"OIDC_ISSUER is set but these are missing: {', '.join(missing)}")
        return self

    @property
    def notify_enabled(self) -> bool:
        return bool(self.bifrost_url and self.bifrost_notify_token)

    @property
    def auth_enabled(self) -> bool:
        return bool(self.oidc_issuer)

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
