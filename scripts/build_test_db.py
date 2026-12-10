#!/usr/bin/env python3
"""Rebuild db/test.db from db/schema.sqlite.sql and db/seed.sql."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "db"
TEST_DB = DB_DIR / "test.db"
SCHEMA = DB_DIR / "schema.sqlite.sql"
SEED = DB_DIR / "seed.sql"


def main() -> int:
    if not SCHEMA.is_file():
        print(f"Missing {SCHEMA}", file=sys.stderr)
        return 1
    if TEST_DB.exists():
        TEST_DB.unlink()
    conn = sqlite3.connect(TEST_DB)
    try:
        conn.executescript(SCHEMA.read_text())
        if SEED.is_file() and SEED.read_text().strip():
            conn.executescript(SEED.read_text())
        conn.commit()
    finally:
        conn.close()
    print(f"Wrote {TEST_DB}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())