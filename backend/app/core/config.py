from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GEMINI_API_KEY: str
    LLM_MODEL: str = "gemini-3.1-flash-lite"
    TAVILY_API_KEY: str

    DATABASE_PATH: str = "./arra.db"
    CHECKPOINT_DATABASE_PATH: str = "./checkpoints.db"

    COOKIE_SECURE: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()