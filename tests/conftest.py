import os
from collections.abc import Iterator

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql://blink:blink@localhost:5432/blink",
)
os.environ.setdefault("PUBLIC_HOST", "localhost")
os.environ.setdefault("PUBLIC_PORT", "8000")

import pytest
from fastapi.testclient import TestClient

from app.db import connection, init_schema
from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    init_schema()
    with connection() as conn:
        conn.execute("TRUNCATE link_clicks, links")
        conn.execute("ALTER SEQUENCE links_id_seq RESTART WITH 1")
    with TestClient(app, follow_redirects=False) as test_client:
        yield test_client
