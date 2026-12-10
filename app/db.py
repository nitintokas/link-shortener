from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

import psycopg
from psycopg.rows import dict_row

from app.settings import get_database_url


def is_sqlite() -> bool:
    return get_database_url().startswith("sqlite:")


def is_postgres() -> bool:
    url = get_database_url()
    return url.startswith("postgresql://") or url.startswith("postgres://")


def _project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _sqlite_path() -> str:
    parsed = urlparse(get_database_url())
    if parsed.scheme != "sqlite":
        raise ValueError("not a sqlite database URL")
    path = unquote(parsed.path)
    if path.startswith("//") and path[2:3] not in (":", ""):
        # sqlite:////abs/path on Unix
        path = path[1:]
    return path


def _statements_from_sql_file(path: Path) -> list[str]:
    lines: list[str] = []
    for line in path.read_text().splitlines():
        if line.strip().startswith("--"):
            continue
        lines.append(line)
    text = "\n".join(lines)
    return [part.strip() for part in text.split(";") if part.strip()]


class CursorResult:
    def __init__(self, cursor: Any, backend: str) -> None:
        self._cursor = cursor
        self._backend = backend

    def fetchone(self) -> dict[str, Any] | None:
        row = self._cursor.fetchone()
        if row is None:
            return None
        if self._backend == "sqlite":
            return {key: row[key] for key in row.keys()}
        return row

    def fetchall(self) -> list[dict[str, Any]]:
        rows = self._cursor.fetchall()
        if self._backend == "sqlite":
            return [{key: row[key] for key in row.keys()} for row in rows]
        return list(rows)


class DbConnection:
    def __init__(self, raw: Any, backend: str) -> None:
        self._raw = raw
        self._backend = backend

    def execute(
        self, sql: str, params: tuple[Any, ...] | list[Any] | None = None
    ) -> CursorResult:
        if self._backend == "sqlite":
            sql = sql.replace("%s", "?")
            cursor = self._raw.execute(sql, params or ())
        else:
            cursor = self._raw.execute(sql, params)
        return CursorResult(cursor, self._backend)


def is_database_error(exc: BaseException) -> bool:
    return isinstance(exc, (psycopg.Error, sqlite3.Error))


@contextmanager
def connection() -> Iterator[DbConnection]:
    if is_sqlite():
        raw = sqlite3.connect(_sqlite_path())
        raw.row_factory = sqlite3.Row
        raw.execute("PRAGMA foreign_keys = ON")
        wrapper = DbConnection(raw, "sqlite")
        try:
            yield wrapper
        except Exception:
            raw.rollback()
            raise
        else:
            raw.commit()
        finally:
            raw.close()
        return

    raw = psycopg.connect(get_database_url(), row_factory=dict_row)
    wrapper = DbConnection(raw, "postgres")
    try:
        yield wrapper
    except Exception:
        raw.rollback()
        raise
    else:
        raw.commit()
    finally:
        raw.close()


def init_schema() -> None:
    if is_sqlite():
        return
    schema_path = _project_root() / "db" / "schema.sql"
    statements = _statements_from_sql_file(schema_path)
    with connection() as conn:
        for statement in statements:
            conn.execute(statement)


def reset_sqlite_data() -> None:
    if not is_sqlite():
        return
    with connection() as conn:
        conn.execute("DELETE FROM link_clicks")
        conn.execute("DELETE FROM links")
        conn.execute("UPDATE links_id_seq SET next_id = 1")