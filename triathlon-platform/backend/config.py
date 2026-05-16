from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    intervals_api_key: str = ""
    intervals_athlete_id: str = "i0"
    anthropic_api_key: str = ""
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    cache_ttl_seconds: int = 300

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
