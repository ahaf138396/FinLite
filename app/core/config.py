from functools import lru_cache
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    app_name: str = "FinLite Accounting"
    environment: str = Field("development", env="ENVIRONMENT")
    debug: bool = Field(True, env="DEBUG")

    # Database
    database_url: str = Field(
        "postgresql+asyncpg://finlite:finlite@localhost:5432/finlite", env="DATABASE_URL"
    )

    # Security
    jwt_secret_key: str = Field("super-secret", env="JWT_SECRET_KEY")
    jwt_refresh_secret_key: str = Field("super-secret-refresh", env="JWT_REFRESH_SECRET_KEY")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_minutes: int = Field(60 * 24 * 7, env="REFRESH_TOKEN_EXPIRE_MINUTES")
    password_salt: str = Field("finlite-salt", env="PASSWORD_SALT")

    # Rate limiting
    rate_limit_per_minute: int = Field(60, env="RATE_LIMIT_PER_MINUTE")

    # CORS
    cors_origins: str = Field("*", env="CORS_ORIGINS")

    # System settings
    default_vat_percent: float = Field(9.0, env="DEFAULT_VAT_PERCENT")

    # Email/SMTP placeholders
    smtp_host: str = Field("smtp.example.com", env="SMTP_HOST")
    smtp_user: str = Field("user", env="SMTP_USER")
    smtp_password: str = Field("password", env="SMTP_PASSWORD")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
