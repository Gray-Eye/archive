import os
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def clear_env():
    """Remove test-specific env vars before each test, restore after."""
    ENV_KEYS = [
        "JOB_FINDER_DB_PATH",
        "JOB_FINDER_DATA_DIR",
        "OLLAMA_URL",
        "OLLAMA_MODEL",
        "BOARD_LINKEDIN_USERNAME",
        "BOARD_LINKEDIN_PASSWORD",
        "BOARD_INDEED_USERNAME",
        "BOARD_INDEED_PASSWORD",
    ]
    saved = {key: os.environ.pop(key, None) for key in ENV_KEYS}
    yield
    for key, value in saved.items():
        if value is not None:
            os.environ[key] = value


@pytest.fixture
def temp_data_dir(tmp_path: Path) -> Path:
    data_dir = tmp_path / ".job-finder"
    data_dir.mkdir(parents=True, exist_ok=True)
    os.environ["JOB_FINDER_DATA_DIR"] = str(data_dir)
    return data_dir


@pytest.fixture
def sample_env_file(temp_data_dir: Path) -> Path:
    env_path = temp_data_dir / ".env"
    env_path.write_text(
        "OLLAMA_URL=http://localhost:11434\nOLLAMA_MODEL=gemma3:4b\n"
    )
    return env_path
