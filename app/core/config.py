from __future__ import annotations

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    frontend_url: str = "http://localhost:3000"
    cors_origins_raw: str = Field(default="http://localhost:3000,http://127.0.0.1:3000", alias="CORS_ORIGINS")

    database_url: str = "postgresql+asyncpg://evsupport:evsupport@postgres:5432/evsupport"
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    liveavatar_api_key: str | None = None
    liveavatar_avatar_id: str = "default-avatar"
    liveavatar_voice_id: str | None = None
    liveavatar_context_id: str | None = None
    liveavatar_base_url: str = "https://api.liveavatar.com"
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str = "support@evcharge.example"

    data_dir: str = "app/data"
    settings_file: str = "app/data/settings.json"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore", protected_namespaces=("model_",))

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins_raw.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
