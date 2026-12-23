from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Configuration de l'application
    APP_NAME: str = "Cafeteria API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Configuration PostgreSQL
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str
    DB_PASSWORD: SecretStr
    DB_NAME: str


    # Configuration ADMIN
    ADMIN_FIRST_NAME: str
    ADMIN_LAST_NAME: str
    ADMIN_USERNAME: str
    ADMIN_PASSWORD: SecretStr

    # Configuration Pydantic
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Configuration JWT
    JWT_SECRET_KEY: SecretStr
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()