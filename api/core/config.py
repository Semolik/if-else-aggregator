import secrets
from typing import List

from pydantic import EmailStr, PostgresDsn, PostgresDsn
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "IF-ELSE-AGGREGATOR"
    SECRET: str = secrets.token_urlsafe(32)
    BACKEND_CORS_ORIGINS: str
    POSTGRES_HOST: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    MAPS_API_KEY: str
    VK_APP: int
    EMAIL_USERNAME: EmailStr
    EMAIL_PASSWORD: str
    EMAIL_FROM: EmailStr
    EMAIL_PORT: int
    EMAIL_SERVER: str
    API_HOST: str
    HOST: str
    FIRST_SUPERUSER_EMAIL: EmailStr
    COOKIE_DOMAIN: str
    MAX_TAGS: int = 1000
    MAX_FAILED_LOGIN_ATTEMPTS: int = 5
    BAN_MINUTES: int = 1
    BAN_MINUTES_MULTIPLIER: int = 2

    @property
    def POSTGRES_URI(self) -> PostgresDsn:
        return f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}/{settings.POSTGRES_DB}"

    @property
    def BACKEND_CORS_ORIGINS_LIST(self) -> List[str]:

        return self.BACKEND_CORS_ORIGINS.split(',')
    user_endpoints_users_count: int = 30

    class Config:
        case_sensitive = True


settings = Settings()
