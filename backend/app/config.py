from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # AIプロバイダ設定
    ai_provider: str = "deepseek"

    # DeepSeek設定
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    # Ollama設定
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"

    # データベース設定
    database_url: str = "sqlite:///./translator.db"

    # CORS設定
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
