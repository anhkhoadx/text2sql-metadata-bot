from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    llm_provider: str = "mock"  # mock | openai
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"

    db_host: str = "127.0.0.1"
    db_port: int = 5432
    db_name: str = "analytics"
    db_user: str = "app"
    db_password: str = "app"

    sql_default_limit: int = 2000
    sql_statement_timeout_ms: int = 5000

settings = Settings()
