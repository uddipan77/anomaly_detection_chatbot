from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_env: str = Field(default="local", alias="APP_ENV")
    app_name: str = Field(default="anomaly-chatbot", alias="APP_NAME")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Postgres
    pg_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    pg_port: int = Field(default=5432, alias="POSTGRES_PORT")
    pg_db: str = Field(default="anomalydb", alias="POSTGRES_DB")
    pg_user: str = Field(default="anomaly", alias="POSTGRES_USER")
    pg_password: str = Field(default="anomaly", alias="POSTGRES_PASSWORD")

    # Groq
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.3-70b-versatile", alias="GROQ_MODEL")

    # Reports
    reports_dir: str = Field(default="artifacts/reports", alias="REPORTS_DIR")

    @property
    def database_url(self) -> str:
        # SQLAlchemy async URL
        return (
            f"postgresql+asyncpg://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_db}"
        )


settings = Settings()
