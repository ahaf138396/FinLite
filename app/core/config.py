from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    app_name: str = "FinLite Accounting"
    environment: str = "development"
    debug: bool = True

    # Database
    database_url: str = "postgresql+asyncpg://finlite:finlite@localhost:5432/finlite"

    # Security
    jwt_secret_key: str = "super-secret"
    jwt_refresh_secret_key: str = "super-secret-refresh"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7
    password_salt: str = "finlite-salt"
    password_hash_scheme: str = "argon2"

    # Rate limiting
    rate_limit_per_minute: int = 60

    # CORS
    cors_origins: str = "*"

    # System settings
    default_vat_percent: float = 9.0

    # Email/SMTP placeholders
    smtp_host: str = "smtp.example.com"
    smtp_user: str = "user"
    smtp_password: str = "password"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
