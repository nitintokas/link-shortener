# Database files

| File | Purpose |
|------|---------|
| `schema.sql` | Postgres DDL for Docker dev (`blink` database). Loaded by the API at startup. |
| `schema.sqlite.sql` | SQLite DDL for pytest. |
| `seed.sql` | Optional seed data when rebuilding `test.db`. |
| `test.db` | Committed SQLite database used only by pytest. |

Keep Postgres and SQLite schemas logically in sync. After changing either schema file, run:

```bash
python scripts/build_test_db.py
```

Commit any changes to `test.db` along with the SQL files.