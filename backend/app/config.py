from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = ""
    anthropic_api_key: str = ""

    redis_url: str = "redis://localhost:6379/0"

    data_dir: Path = Path("./data")
    max_upload_mb: int = 200
    retention_seconds: int = 3600

    whisper_model: str = "whisper-1"
    haiku_model: str = "claude-haiku-4-5"

    allowed_origins: str = "http://localhost:3000"

    queue_name: str = "clearcast"

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
