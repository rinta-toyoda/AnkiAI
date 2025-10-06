from typing import List, Union, Optional
from pathlib import Path

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=True,
        env_file=".env",
        extra="ignore"  # Ignore extra environment variables
    )

    # Basic API settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "AnkiAI"
    SERVER_NAME: str = "AnkiAI"
    SERVER_HOST: AnyHttpUrl = "http://localhost"

    # CORS settings for frontend communication
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = ["http://localhost:3000", "http://localhost:8080"]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # OpenAI settings
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Google Cloud Text-to-Speech settings
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None
    TTS_LANGUAGE_CODE: str = "cmn-CN"

    @property
    def upload_path(self) -> Path:
        """Get upload directory as Path object."""
        return Path(self.UPLOAD_FOLDER)


settings = Settings()