"""Configuration for TaskFlow."""

from pathlib import Path

DEFAULT_DB_PATH = Path.home() / ".taskflow" / "tasks.db"


def get_db_path() -> Path:
    db_path = DEFAULT_DB_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return db_path
