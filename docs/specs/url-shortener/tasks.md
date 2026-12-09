# URL shortener tasks

Do not start these until the user explicitly confirms implementation. For each phase, write the failing test, run it, then write the minimum code that makes it pass. Details are in [plan.md](./plan.md). Acceptance criteria numbers refer to [spec.md](./spec.md).

## Phase 1 — Base62

- [x] Add a failing `tests/test_base62.py` for criterion 2: `encode(0) == "0"`, `encode(1) == "1"`, `encode(10) == "a"`, `encode(35) == "z"`, `encode(36) == "A"`, `encode(61) == "Z"`, `encode(62) == "10"`, and a negative value raises.
- [x] Run that test and confirm it fails because `app.base62` does not exist.
- [x] Add `app/base62.py` with the shortest encoding and the alphabet from the plan. Re-run the test.

## Phase 2 — Create a link

- [x] Add failing API tests in `tests/test_links.py` for criteria 1, 2, 3, and 7: `POST /api/links` returns 201 and `short_url` of the form `localhost:8000/<slug>`; two creates get increasing ids and slugs from `encode`; the same long URL twice yields two slugs; a new link has `click_count` 0, `last_clicked_at` null, and an empty click list.
- [x] Run those tests and confirm they fail because the app and routes do not exist.
- [x] Add `requirements.txt`, `app/settings.py`, `app/db.py` (`links` and `link_clicks` without the slug unique index yet), `app/schemas.py`, `app/links.py` create and list, `app/routers/links.py`, `app/main.py`, and `tests/conftest.py` (Postgres, truncate, restart `links_id_seq`). Skip reserved slugs `api`, `docs`, `redoc`, and `openapi.json`. Re-run the phase 1 and phase 2 tests.

## Phase 3 — Redirect and click history

- [x] Add failing tests for criteria 4, 5, 6, and 8: `GET /{slug}` is 302 to the stored long URL; click count and `last_clicked_at` update; one history row stores the TestClient IP and `User-Agent`; an unknown slug is 404 and writes no click.
- [x] Run those tests and confirm they fail because `GET /{slug}` is missing.
- [x] Add the click transaction in `app/links.py` and `app/routers/redirect.py`. Re-run the phase 3 tests.

## Phase 4 — Validation and the slug index

- [x] Add failing tests for criteria 9 and 10: empty, schemeless, `javascript:`, `ftp:`, and relative URLs return 422 and do not insert; `https://example.com/ok` still inserts; `pg_indexes` shows a unique index on `links.slug`.
- [x] Run those tests and confirm the index assertion fails and the bad URLs are not rejected yet.
- [x] Reject unusable long URLs (http or https, host present, at most 2048 characters) and add unique index `links_slug_idx`. Re-run the full pytest suite.

## Phase 5 — Web UI

- [x] Add a failing Vitest test that the create form renders the `short_url` from a successful action (criterion 11).
- [x] Run it and confirm it fails because the form does not exist.
- [x] Add the Next.js app, `frontend/app/links.ts` (`createLink` posts to `${API_URL}/api/links`), `create-link-form.tsx`, and the create section of `page.tsx`. Re-run the form test.
- [x] Add a failing test that the list shows `click_count` and `last_clicked_at`, and shows an unset last click as not yet clicked (criterion 12).
- [x] Run it and confirm it fails.
- [x] Add `listLinks` and the list on `page.tsx`. Re-run the list test.
- [x] Add a failing test that history renders `ip_address` and `user_agent` (criterion 13).
- [x] Run it and confirm it fails.
- [x] Add `listClicks` and `frontend/app/links/[slug]/page.tsx`. Re-run the history test.
- [x] Add a failing test that `createLink`, `listLinks`, and `listClicks` call `${API_URL}/api/links` and do not request `GET /{slug}` (criterion 14).
- [x] Run it and confirm the current server actions already match, or fix them until they do. Do not add `frontend/app/[slug]/page.tsx`.

## Phase 6 — Compose

- [x] Remove the `worker` service and the payment env vars from `compose.yml`. Set `PUBLIC_HOST=localhost` and `PUBLIC_PORT=8000` on `api`. Leave `API_URL` on `web`.
- [x] Re-run pytest. Start the Compose stack only if implementation of the app is already in place, and confirm the API answers `POST /api/links` and `GET /{slug}`.

## Finish

- [x] Check validation, security, error handling, database behavior, and consistency against the finish list in [plan.md](./plan.md).
- [x] Check off the criteria in [spec.md](./spec.md) that passing tests cover. Leave any gap checked off here or move it to Future goals in `.cursor/context.md`.
- [x] Move the shipped work to Completed goals in `.cursor/context.md`.
