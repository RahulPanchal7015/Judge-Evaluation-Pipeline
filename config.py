from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    groq_api_key: str
    judge_model: str = "mixtral-8x7b-32768"
    log_file: str = "logs/judge_audit.jsonl"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()