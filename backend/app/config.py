from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "postgresql+asyncpg://indexops:devpass@localhost:5432/indexops_dev"
    DATABASE_URL_SYNC: str = "postgresql://indexops:devpass@localhost:5432/indexops_dev"
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    SCHEDULER_ENABLED: bool = True
    DAILY_CALC_HOUR: int = 17
    DAILY_CALC_MINUTE: int = 15


settings = Settings()
