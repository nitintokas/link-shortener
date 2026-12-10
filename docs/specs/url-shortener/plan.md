# URL shortener plan

Behavior is fixed in [spec.md](./spec.md). This plan names the files, the API, the data model, and the tests that prove each acceptance criterion. No application code is written from this document until an explicit implement confirmation.

## Runtime

Postgres, FastAPI, and Next.js stay the three services. The Compose `worker` service runs `app.extraction_worker`, which this project does not have, so that service is removed. Payment env vars (`MOCK_CHECKOUT_BASE_URL`, `WEBHOOK_SECRET`, `DEV_API_KEY`, `MERCHANT_API_KEY`, `MOCK_CHECKOUT_PUBLIC_URL`, `REVIEWER_ID`) are removed. The API keeps `DATABASE_URL` and gains `PUBLIC_HOST` (default `localhost`) and `PUBLIC_PORT` (default `8000`). The web service keeps `API_URL` (`http://api:8000` in Compose, `http://localhost:8000` on the host).

The API process listens on port 8000. Compose publishes `8000:8000`. Short links are built as `localhost:<PUBLIC_PORT>/<slug>` with no scheme, which matches acceptance criterion 1.

```mermaid
sequenceDiagram
  participant Browser
  participant Web as Next.js
  participant API as FastAPI
  participant DB as Postgres
  Browser->>Web: Submit long URL
  Web->>API: POST /api/links
  API->>DB: Allocate id, store link
  API-->>Web: localhost:8000/slug
  Web-->>Browser: Show short link
  Browser->>API: GET /slug
  API->>DB: Increment count, insert click
  API-->>Browser: 302 to long URL
```

## Slugs

`app/base62.py` encodes a non-negative integer with alphabet `0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ`, least padding, so the result is the shortest representation.

| id | slug |
|----|------|
| 0 | `0` |
| 1 | `1` |
| 10 | `a` |
| 35 | `z` |
| 36 | `A` |
| 61 | `Z` |
| 62 | `10` |

The monotonic id is `nextval('links_id_seq')`, starting at 1. The slug is `encode(id)`. A later create always receives a greater id. The same long URL is inserted again as a new row.

FastAPI will own a few single-segment paths, and every base62 string is some integer, so a generated slug can eventually equal one of those paths. Before insert, if the slug is `api`, `docs`, `redoc`, or `openapi.json`, take the next id and encode again. Those ids are gaps. `GET /{slug}` remains the redirect. Docs stay on the default FastAPI paths.

## Data model

DDL is stored in the repo: [`db/schema.sql`](../../../db/schema.sql) for Postgres (loaded by `init_schema` on API startup) and [`db/schema.sqlite.sql`](../../../db/schema.sqlite.sql) for the pytest file [`db/test.db`](../../../db/test.db). Keep both schemas logically in sync; rebuild `test.db` with `scripts/build_test_db.py` after changes.

Postgres types at runtime:

`links`

| column | type | notes |
|---|---|---|
| id | bigint primary key | value from `links_id_seq` |
| slug | text not null | shortest base62 of `id` |
| long_url | text not null | the submitted URL |
| click_count | integer not null default 0 | |
| created_at | timestamptz not null | set on insert |
| last_clicked_at | timestamptz null | set on each open |

`link_clicks`

| column | type | notes |
|---|---|---|
| id | bigint generated always as identity primary key | orders history; not shown as click data |
| link_id | bigint not null references links(id) | |
| ip_address | text not null | socket peer (`request.client.host`) |
| user_agent | text not null | `User-Agent` header, or empty string when missing |

Acceptance criterion 10 is a unique index on `links.slug` (`links_slug_idx`). A second index on `link_clicks.link_id` supports history reads. Click rows store only IP and user agent, plus the foreign key and the row id needed to keep order. No click timestamp column.

Create and the click update each run in one transaction. The click transaction is `UPDATE links SET click_count = click_count + 1, last_clicked_at = now() WHERE slug = %s RETURNING ...` and then `INSERT` into `link_clicks`. If the update matches no row, the transaction ends with no insert and the API returns 404. A database error returns 500 and does not redirect.

## API

Sync FastAPI routes. Pydantic v2 request and response models. No authentication.

`POST /api/links`

- Body: `{ "long_url": string }`
- 201 `LinkResponse`: `slug`, `short_url`, `long_url`, `click_count`, `created_at`, `last_clicked_at`
- `short_url` is `f"{PUBLIC_HOST}:{PUBLIC_PORT}/{slug}"`
- New row even when `long_url` already exists
- `click_count` is 0 and `last_clicked_at` is null

A usable long URL has scheme `http` or `https`, a host, and length at most 2048 characters. Anything else, including an empty body, a missing scheme, `javascript:`, `data:`, `ftp:`, and a relative path, is 422 and inserts nothing.

`GET /api/links`

- 200 list of `LinkResponse`, newest id first

`GET /api/links/{slug}/clicks`

- 200 list of `{ "ip_address", "user_agent" }` in insert order (oldest first)
- 404 when the slug does not exist, with detail `Link not found`

`GET /{slug}`

- Known slug: record the click, then `302` with `Location` set to the stored long URL. Status is 302 so a later open is not served from a cached permanent redirect.
- Unknown slug: `404` detail `Link not found`, no click row, no counter change
- IP is the connection peer. User agent is the request header.

`/api/links` is registered as a static path so it is not handled by `GET /{slug}`.

## Files

Backend:

- `requirements.txt` — FastAPI, Uvicorn, Pydantic v2, psycopg, pytest, httpx
- `app/main.py` — lifespan calls `init_schema`, includes routers
- `app/settings.py` — `DATABASE_URL`, `PUBLIC_HOST`, `PUBLIC_PORT`
- `app/db.py` — connection context manager, `init_schema`
- `app/base62.py` — `encode`
- `app/links.py` — create, list, list clicks, open
- `app/schemas.py` — `LinkCreate`, `LinkResponse`, `ClickResponse`
- `app/routers/links.py` — `/api/links` routes
- `app/routers/redirect.py` — `GET /{slug}`
- `tests/conftest.py` — Postgres `TestClient`, truncate and restart `links_id_seq` per test
- `tests/test_base62.py`
- `tests/test_links.py`

Frontend (Next.js App Router, server actions, no secrets in the client):

- `frontend/package.json`, `frontend/package-lock.json`, `frontend/tsconfig.json`, `frontend/next.config.ts`
- `frontend/app/globals.css` — `btn-primary`, `card`, `page-header`, `form-grid`, table classes
- `frontend/app/layout.tsx`
- `frontend/app/page.tsx` — create form and link list
- `frontend/app/create-link-form.tsx` — client form, `useActionState`
- `frontend/app/links.ts` — `"use server"` functions that call `API_URL`
- `frontend/app/links/[slug]/page.tsx` — click history
- `frontend/app/links.test.ts` — server actions call the API
- `frontend/app/create-link-form.test.tsx` — form shows the returned short link
- `frontend/app/link-list.test.tsx` — list shows click count and last clicked
- `frontend/app/click-history.test.tsx` — history shows IP and user agent

There is no `frontend/app/[slug]/page.tsx`. The UI never serves the redirect.

`compose.yml` — drop `worker` and the payment env vars; set `PUBLIC_HOST` and `PUBLIC_PORT` on `api`.

## How tests prove the spec

Pytest uses Postgres from `DATABASE_URL`. Frontend tests use Vitest and Testing Library with `fetch` mocked at the server-action boundary. Redirect behavior is proven only by the API tests.

| Criterion | Test |
|---|---|
| 1 | `POST /api/links` with `https://example.com/a` returns 201 and `short_url` matches `localhost:8000/` plus an alphanumeric slug. `PUBLIC_PORT` in the test is 8000. |
| 2 | `encode` matches the table above, including no padding for 62 → `10`. Two creates return slugs equal to `encode` of increasing ids. |
| 3 | Two posts of the same long URL return different slugs and different `short_url` values. |
| 4 | `GET /{slug}` returns 302 and `Location` equal to the stored long URL. |
| 5 | After that GET, `GET /api/links` shows `click_count` 1 and `last_clicked_at` set. A second GET makes `click_count` 2 and `last_clicked_at` greater than or equal to the first click time. |
| 6 | `GET /{slug}` with `User-Agent: pytest-agent` appends one click whose `user_agent` is `pytest-agent` and whose `ip_address` is the TestClient peer (`testclient`). |
| 7 | A new link has `click_count` 0, `last_clicked_at` null, and `GET /api/links/{slug}/clicks` returns `[]`. |
| 8 | `GET /missing-slug` returns 404. The click-row count is unchanged, and an existing link’s `click_count` is unchanged. |
| 9 | Empty, schemeless, `javascript:`, `ftp:`, and relative values return 422. The link count is unchanged. `https://example.com/ok` still creates a link. |
| 10 | `pg_indexes` shows a unique index on `links.slug`. |
| 11 | The create form, given a successful action result, renders `short_url`. |
| 12 | The list renders `click_count` and `last_clicked_at` for each link, and renders an unset last click as not yet clicked. |
| 13 | The history view renders each click’s `ip_address` and `user_agent`. |
| 14 | `createLink`, `listLinks`, and `listClicks` call `${API_URL}/api/links` and do not request `GET /{slug}`. API tests already show the redirect and the click write on `GET /{slug}`. |

## Finish checks (during implementation, not now)

- Validation: unusable URLs are 422 and do not insert.
- Security: no auth, by the spec. Redirect targets are only stored `http` and `https` URLs. The click IP is the socket peer, not a client-supplied forwarded header.
- Error handling: unknown slug is 404 with detail `Link not found`. Database failure on open does not redirect.
- Database: create and click are single transactions. `click_count` updates with `click_count + 1`. The slug index is unique.
- Consistency: sync routes, Pydantic response models, server actions in `frontend/app/links.ts`, shared CSS class names.
