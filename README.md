# link-shortener

Shorten long URLs and track clicks. FastAPI handles redirects and persistence; Next.js is the create-and-stats UI. Postgres stores links and click history.

## Stack

- **API:** FastAPI, Postgres, base62 slugs from a monotonic id
- **Web:** Next.js 15 (App Router), server actions
- **Dev:** Docker Compose (`postgres`, `api`, `web`)

Short links look like `localhost:8000/<slug>`. Opening them hits the API (302 to the long URL), not the Next.js app.

## Run locally

```bash
docker compose up -d --build
```

- UI: http://localhost:3000
- API: http://localhost:8000
- API docs: http://localhost:8000/docs

## Tests

API tests use the committed SQLite file **[`db/test.db`](db/test.db)** (same tables and indexes as dev Postgres). Pytest copies that file per test; **Docker is not required** for `pytest`. Local dev still uses Postgres (`blink`) via Compose.

Schema lives in [`db/schema.sql`](db/schema.sql) (Postgres) and [`db/schema.sqlite.sql`](db/schema.sqlite.sql) (SQLite). Rebuild the test database after schema changes:

```bash
python scripts/build_test_db.py
```

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/pytest
```

```bash
# Frontend
cd frontend && npm ci && npm test
```

## Spec

Behavior and acceptance criteria: [docs/specs/url-shortener/spec.md](docs/specs/url-shortener/spec.md).