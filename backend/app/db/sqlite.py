import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.core.config import get_settings


def _resolve_db_path() -> Path:
    settings = get_settings()
    return settings.sqlite_db_path


def initialize_database() -> None:
    db_path = _resolve_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                content_type TEXT NOT NULL,
                blob_name TEXT,
                blob_url TEXT,
                extracted_text TEXT,
                entities_json TEXT,
                status TEXT NOT NULL DEFAULT 'uploaded',
                error_message TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_documents_filename
            ON documents (filename)
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_documents_status
            ON documents (status)
            """
        )
        connection.commit()


@contextmanager
def get_db_connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(_resolve_db_path())
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
