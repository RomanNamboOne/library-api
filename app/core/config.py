from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://libuser:libpass@db:5432/library_db"
    redis_url: str = "redis://redis:6379/0"
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_ttl: int = 45
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    def model_post_init(self, __context) -> None:
        if self.database_url.startswith("postgresql://"):
            object.__setattr__(
                self,
                "database_url",
                self.database_url.replace("postgresql://", "postgresql+asyncpg://", 1),
            )


@lru_cache
def get_settings() -> Settings:
    return Settings()