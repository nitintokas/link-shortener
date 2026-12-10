import os
import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
TEST_DB_TEMPLATE = ROOT / "db" / "test.db"

if not TEST_DB_TEMPLATE.is_file():
    raise RuntimeError(
        f"Missing {TEST_DB_TEMPLATE}. Run: python scripts/build_test_db.py"
    )

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_TEMPLATE}"
os.environ.setdefault("PUBLIC_HOST", "localhost")
os.environ.setdefault("PUBLIC_PORT", "8000")

from app.db import reset_sqlite_data  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    db_copy = tmp_path / "test.db"
    shutil.copy(TEST_DB_TEMPLATE, db_copy)
    os.environ["DATABASE_URL"] = f"sqlite:///{db_copy}"
    reset_sqlite_data()
    with TestClient(app, follow_redirects=False) as test_client:
        yield test_client