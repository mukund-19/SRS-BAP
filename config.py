import os
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    gemini_api_key: str

    class Config:
        env_file = ".env"
        case_sensitive = False


def get_settings() -> Settings:
    env_path = Path(__file__).parent.parent / ".env"
    return Settings(_env_file=str(env_path))
