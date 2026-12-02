from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from src.config import Settings
from src.db.connection import init_db

app = typer.Typer(
    name="job-finder",
    help="Autonomous job application pipeline",
    no_args_is_help=True,
)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        console.print("job-finder v0.1.0")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        help="Show version and exit",
        callback=_version_callback,
        is_eager=True,
    ),
) -> None:
    pass


@app.command()
def init() -> None:
    """Initialize job-finder data directory and database."""
    settings = Settings()
    data_dir = settings.data_dir
    db_path = settings.db_path

    data_dir.mkdir(parents=True, exist_ok=True)

    _write_env_template(data_dir)

    init_db(db_path)

    typer.echo("job-finder initialized")
    typer.echo(f"  Data directory: {data_dir}")
    typer.echo(f"  Database:       {db_path}")

    _print_config_table(settings)


@app.command()
def config() -> None:
    """Show current configuration."""
    settings = Settings()
    _print_config_table(settings)


def _write_env_template(data_dir: Path) -> None:
    template_path = data_dir / ".env.template"
    if not template_path.exists():
        template_path.write_text(
            "# job-finder Configuration\n"
            "# Copy this file to .env and fill in your values\n\n"
            "# Ollama\n"
            "# OLLAMA_URL=http://localhost:11434\n"
            "# OLLAMA_MODEL=gemma3:4b\n\n"
            "# Data directory (default: ~/.job-finder)\n"
            "# JOB_FINDER_DATA_DIR=\n\n"
            "# Board Credentials\n"
            "# BOARD_LINKEDIN_USERNAME=\n"
            "# BOARD_LINKEDIN_PASSWORD=\n"
            "# BOARD_INDEED_USERNAME=\n"
            "# BOARD_INDEED_PASSWORD=\n"
        )


def _print_config_table(settings: Settings) -> None:
    table = Table(title="Current Configuration")
    table.add_column("Key", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Ollama URL", settings.ollama_url)
    table.add_row("Ollama Model", settings.ollama_model)
    table.add_row("Data Directory", str(settings.data_dir))
    table.add_row("Database Path", str(settings.db_path))
    table.add_row("Embedding Dim", str(settings.embedding_dim))
    MASKED_FIELDS = {"password", "token", "secret", "api_key"}

    if settings.board_credentials:
        for board, creds in settings.board_credentials.items():
            display_parts = []
            for k, v in creds.items():
                if k in MASKED_FIELDS:
                    display_parts.append(f"{k}=****")
                else:
                    display_parts.append(f"{k}={v}")
            table.add_row(f"Board: {board}", ", ".join(display_parts))
    console.print(table)
