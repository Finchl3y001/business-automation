from functools import lru_cache

from pydantic import SecretStr, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SECRET_KEY: SecretStr
    REFRESH_SECRET_KEY: SecretStr
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    SYNC_URL: str
    ASYNC_URL: str

    # SMTP Configuration
    EMAIL_FROM: str
    SMTP_HOST: str
    SMTP_PORT: int     
    SMTP_STARTTLS: bool
    SMTP_USER: str
    SMTP_PASSWORD: str    

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

#Used lru_cache so the file is read once from disk instead of on every request
@lru_cache
def get_settings() -> Settings:
    return Settings()


