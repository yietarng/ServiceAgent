from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8"
    )

    openai_api_key: str
    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str = "service_agent"
    db_user: str
    db_password: str
    max_verification_retries: int = 2
    llm_model: str = "gpt-4o"
    llm_temperature: float = 0.2


settings = Settings()
