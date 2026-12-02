from pathlib import Path

from typer.testing import CliRunner


class TestInitCommand:
    def test_init_creates_data_directory(self, tmp_path: Path, temp_data_dir: Path):
        from src.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["init"])
        assert result.exit_code == 0
        assert temp_data_dir.exists()

    def test_init_creates_env_template(self, tmp_path: Path, temp_data_dir: Path):
        from src.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["init"])
        assert result.exit_code == 0
        assert (temp_data_dir / ".env.template").exists()

    def test_init_prints_success(self, temp_data_dir: Path):
        from src.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["init"])
        assert "initialized" in result.stdout.lower()

    def test_init_shows_db_path(self, temp_data_dir: Path):
        from src.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["init"])
        db_path_str = str(temp_data_dir / "job-finder.db")
        assert db_path_str.lower() in result.stdout.lower()

    def test_init_is_idempotent(self, temp_data_dir: Path):
        from src.cli import app

        runner = CliRunner()
        result1 = runner.invoke(app, ["init"])
        result2 = runner.invoke(app, ["init"])
        assert result1.exit_code == 0
        assert result2.exit_code == 0


class TestVersionFlag:
    def test_version_flag_displays_version(self):
        from src.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0


class TestHelp:
    def test_help_shows_commands(self):
        from src.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["--help"])
        assert "init" in result.stdout
        assert "config" in result.stdout
