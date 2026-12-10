import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from app.settings import get_database_url

ROOT = Path(__file__).resolve().parent.parent
TEST_DB_TEMPLATE = ROOT / "db" / "test.db"


def test_uses_sqlite_not_postgres(client: TestClient) -> None:
    url = get_database_url()
    assert url.startswith("sqlite://")
    assert "postgresql" not in url
    assert "blink@" not in url


def test_committed_test_db_has_schema() -> None:
    conn = sqlite3.connect(TEST_DB_TEMPLATE)
    try:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
            ).fetchall()
        }
    finally:
        conn.close()
    assert tables >= {"links", "link_clicks", "links_id_seq"}