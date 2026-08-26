from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DAVE"
    app_full_name: str = "Digital Assistant for Versatile Execution"
    version: str = "0.1.0"
    debug: bool = True

    openai_api_key: str | None = None
    openai_model: str = "gpt-5.6"

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3:4b"

    database_path: str = "data/memory/dave.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()