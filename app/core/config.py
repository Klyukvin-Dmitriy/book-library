from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg2://library:library@localhost:5432/book_library"
    secret_key: str = "dev-secret-key-book-library-change-in-prod"
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"
    admin_email: str = "admin@example.com"
    admin_password: str = "admin123"


@lru_cache
def get_settings() -> Settings:
    return Settings()
