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

```bash
# API (Postgres on localhost:5432, user/db blink)
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/pytest

# Frontend
cd frontend && npm ci && npm test
```

## Spec

Behavior and acceptance criteria: [docs/specs/url-shortener/spec.md](docs/specs/url-shortener/spec.md).