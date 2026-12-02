import os
from pathlib import Path

import pytest
from pydantic import ValidationError


class TestConfigDefaults:
    def test_uses_default_ollama_url(self):
        from src.config import Settings

        settings = Settings()
        assert settings.ollama_url == "http://localhost:11434"

    def test_uses_default_ollama_model(self):
        from src.config import Settings

        settings = Settings()
        assert settings.ollama_model == "gemma3:4b"

    def test_uses_default_data_dir_from_home(self):
        from src.config import Settings

        settings = Settings()
        expected = Path.home() / ".job-finder"
        assert settings.data_dir == expected

    def test_uses_default_db_path_from_data_dir(self):
        from src.config import Settings

        settings = Settings()
        expected = Path.home() / ".job-finder" / "job-finder.db"
        assert settings.db_path == expected

    def test_uses_default_embedding_dim(self):
        from src.config import Settings

        settings = Settings()
        assert settings.embedding_dim == 384


class TestConfigFromEnv:
    def test_reads_ollama_url_from_env(self):
        os.environ["OLLAMA_URL"] = "http://custom:8080"
        from src.config import Settings

        settings = Settings()
        assert settings.ollama_url == "http://custom:8080"

    def test_reads_model_from_env(self):
        os.environ["OLLAMA_MODEL"] = "phi4:latest"
        from src.config import Settings

        settings = Settings()
        assert settings.ollama_model == "phi4:latest"

    def test_reads_data_dir_from_env(self, temp_data_dir: Path):
        from src.config import Settings

        settings = Settings()
        assert settings.data_dir == temp_data_dir

    def test_db_path_follows_data_dir(self, temp_data_dir: Path):
        from src.config import Settings

        settings = Settings()
        assert settings.db_path == temp_data_dir / "job-finder.db"

    def test_reads_board_credentials(self):
        os.environ["BOARD_LINKEDIN_USERNAME"] = "user@example.com"
        os.environ["BOARD_LINKEDIN_PASSWORD"] = "s3cret"
        os.environ["BOARD_INDEED_USERNAME"] = "indeed_user"
        os.environ["BOARD_INDEED_PASSWORD"] = "indeed_pass"
        from src.config import Settings

        settings = Settings()
        assert settings.board_credentials["linkedin"]["username"] == "user@example.com"
        assert settings.board_credentials["linkedin"]["password"] == "s3cret"
        assert settings.board_credentials["indeed"]["username"] == "indeed_user"
        assert settings.board_credentials["indeed"]["password"] == "indeed_pass"

    def test_board_credentials_default_to_empty(self):
        from src.config import Settings

        settings = Settings()
        assert settings.board_credentials == {}


class TestConfigValidation:
    def test_rejects_empty_ollama_url(self):
        os.environ["OLLAMA_URL"] = ""
        from src.config import Settings

        with pytest.raises(ValidationError):
            Settings()

    def test_rejects_empty_model(self):
        os.environ["OLLAMA_MODEL"] = ""
        from src.config import Settings

        with pytest.raises(ValidationError):
            Settings()

    def test_accepts_minimal_config(self):
        from src.config import Settings

        settings = Settings()
        assert settings.ollama_url is not None
        assert settings.ollama_model is not None

    def test_data_dir_is_absolute_path(self, temp_data_dir: Path):
        from src.config import Settings

        settings = Settings()
        assert settings.data_dir.is_absolute()

    def test_db_path_is_absolute_path(self, temp_data_dir: Path):
        from src.config import Settings

        settings = Settings()
        assert settings.db_path.is_absolute()

    def test_db_path_ends_with_db(self, temp_data_dir: Path):
        from src.config import Settings

        settings = Settings()
        assert str(settings.db_path).endswith(".db")
