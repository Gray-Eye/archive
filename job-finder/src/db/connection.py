from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine import Connection

from src.db.schema import metadata

DEFAULT_DB_DIR = Path.home() / ".job-finder"
DEFAULT_DB_PATH = DEFAULT_DB_DIR / "job-finder.db"


def get_db_path() -> Path:
    return DEFAULT_DB_PATH


def get_engine(db_path: Path | str | None = None) -> Engine:
    if db_path is None:
        db_path = get_db_path()
    engine = create_engine(f"sqlite:///{db_path}", echo=False)

    @event.listens_for(engine, "connect")
    def set_wal_mode(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()

    return engine


def init_db(db_path: Path | str | None = None) -> Engine:
    if db_path is None:
        db_path = get_db_path()
    if isinstance(db_path, str):
        db_path = Path(db_path)
    if str(db_path) != ":memory:":
        db_path.parent.mkdir(parents=True, exist_ok=True)
    engine = get_engine(db_path)
    metadata.create_all(engine)
    return engine


@contextmanager
def get_db(db_path: Path | str | None = None) -> Generator[Connection, None, None]:
    engine = get_engine(db_path)
    with engine.begin() as conn:
        yield conn


def dispose_engine(engine: Engine) -> None:
    engine.dispose()
