from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

SECRET_KEY_PLACEHOLDER = "change-me-before-deployment"


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://ra_portal:ra_portal@localhost:5432/ra_portal"
    test_database_url: str = "postgresql+psycopg://ra_portal:ra_portal@localhost:5432/ra_portal_test"
    app_env: str = "development"
    secret_key: str = SECRET_KEY_PLACEHOLDER
    access_token_expire_minutes: int = 60
    jwt_algorithm: str = "HS256"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
