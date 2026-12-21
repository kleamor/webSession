from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from the local .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    sql_echo: bool = False
    graphql_introspection: bool = True
    frontend_origin: str = "http://localhost:3000"
    secret_key: str = Field(min_length=32)
    access_token_minutes: int = 15
    ai_mode: str = "mock"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1024
    search_min_score: float = 0.15


settings = Settings()
