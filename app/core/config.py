from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Nistula Technical Assessment"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str

    ANTHROPIC_API_KEY: str
    ANTHROPIC_MODEL: str = "claude-3-haiku-20240307"

    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()