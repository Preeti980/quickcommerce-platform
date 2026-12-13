from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All configuration comes from environment variables (see .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "QuickCommerce Platform API"
    DATABASE_URL: str = "sqlite:///./dev.db"
    AUTO_CREATE_TABLES: bool = True

    JWT_SECRET: str = "dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    BCRYPT_ROUNDS: int = 12

    CORS_ORIGINS: str = "http://localhost:3000"
    DEFAULT_COMMISSION_RATE: float = 0.10

    SCRAPER_MODE: str = "mock"  # mock | live
    ENABLE_SCHEDULER: bool = True
    SCRAPE_INTERVAL_MINUTES: int = 30
    TRACKED_QUERIES: str = "milk,salt,atta,oil,maggi,butter"

    BLINKIT_API_URL: str = ""
    BLINKIT_API_KEY: str = ""
    ZEPTO_API_URL: str = ""
    ZEPTO_API_KEY: str = ""

    ADMIN_EMAIL: str = "admin@example.com"
    ADMIN_PASSWORD: str = "Admin@12345"

    @property
    def database_url(self) -> str:
        # Heroku/Supabase style URLs sometimes start with postgres://
        url = self.DATABASE_URL
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql+psycopg2://", 1)
        elif url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
        return url

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def tracked_queries_list(self) -> list[str]:
        return [q.strip() for q in self.TRACKED_QUERIES.split(",") if q.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
