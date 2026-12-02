import os
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _parse_board_credentials() -> dict[str, dict[str, str]]:
    credentials: dict[str, dict[str, str]] = {}
    for key, value in os.environ.items():
        parts = key.split("_", 2)
        if len(parts) == 3 and parts[0] == "BOARD" and value:
            board = parts[1].lower()
            field = parts[2].lower()
            if board not in credentials:
                credentials[board] = {}
            credentials[board][field] = value
    return credentials


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore",
        frozen=True,
    )

    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "gemma3:4b"

    data_dir: Path = Field(
        default_factory=lambda: Path.home() / ".job-finder",
        alias="JOB_FINDER_DATA_DIR",
    )

    embedding_dim: int = 384

    board_credentials: dict[str, dict[str, str]] = Field(
        default_factory=_parse_board_credentials
    )

    @property
    def db_path(self) -> Path:
        return self.data_dir / "job-finder.db"

    @field_validator("ollama_url")
    @classmethod
    def validate_ollama_url(cls, v: str) -> str:
        if not v:
            raise ValueError("ollama_url must not be empty")
        return v

    @field_validator("ollama_model")
    @classmethod
    def validate_ollama_model(cls, v: str) -> str:
        if not v:
            raise ValueError("ollama_model must not be empty")
        return v
