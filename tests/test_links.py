import os
import re
from datetime import datetime

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.base62 import ALPHABET, encode

SLUG_RE = re.compile(r"^[0-9a-zA-Z]+$")
SHORT_URL_RE = re.compile(r"^localhost:8000/[0-9a-zA-Z]+$")


def _link_id(slug: str) -> int:
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        row = conn.execute("SELECT id FROM links WHERE slug = %s", (slug,)).fetchone()
    assert row is not None
    return int(row[0])


def _click_row_count() -> int:
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        row = conn.execute("SELECT count(*) FROM link_clicks").fetchone()
    assert row is not None
    return int(row[0])


def _decode(slug: str) -> int:
    value = 0
    for char in slug:
        value = value * 62 + ALPHABET.index(char)
    return value


def _link_count() -> int:
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        row = conn.execute("SELECT count(*) FROM links").fetchone()
    assert row is not None
    return int(row[0])


def test_create_link_returns_short_url(client: TestClient) -> None:
    response = client.post("/api/links", json={"long_url": "https://example.com/a"})
    assert response.status_code == 201
    body = response.json()
    assert SLUG_RE.fullmatch(body["slug"])
    assert body["short_url"] == f"localhost:8000/{body['slug']}"
    assert SHORT_URL_RE.fullmatch(body["short_url"])
    assert "://" not in body["short_url"]
    assert body["long_url"] == "https://example.com/a"


def test_slugs_match_base62_of_increasing_ids(client: TestClient) -> None:
    first = client.post("/api/links", json={"long_url": "https://example.com/a"})
    second = client.post("/api/links", json={"long_url": "https://example.com/b"})
    assert first.status_code == 201
    assert second.status_code == 201
    first_body = first.json()
    second_body = second.json()
    first_id = _link_id(first_body["slug"])
    second_id = _link_id(second_body["slug"])
    assert second_id > first_id
    assert first_body["slug"] == encode(first_id)
    assert second_body["slug"] == encode(second_id)


def test_same_long_url_gets_different_slugs(client: TestClient) -> None:
    payload = {"long_url": "https://example.com/same"}
    first = client.post("/api/links", json=payload)
    second = client.post("/api/links", json=payload)
    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["slug"] != second.json()["slug"]
    assert first.json()["short_url"] != second.json()["short_url"]
    assert first.json()["long_url"] == payload["long_url"]
    assert second.json()["long_url"] == payload["long_url"]


def test_new_link_has_no_clicks(client: TestClient) -> None:
    created = client.post("/api/links", json={"long_url": "https://example.com/a"})
    assert created.status_code == 201
    body = created.json()
    assert body["click_count"] == 0
    assert body["last_clicked_at"] is None
    clicks = client.get(f"/api/links/{body['slug']}/clicks")
    assert clicks.status_code == 200
    assert clicks.json() == []
    listed = client.get("/api/links")
    assert listed.status_code == 200
    rows = listed.json()
    assert rows[0]["slug"] == body["slug"]
    assert rows[0]["click_count"] == 0
    assert rows[0]["last_clicked_at"] is None


def test_list_links_newest_id_first(client: TestClient) -> None:
    first = client.post("/api/links", json={"long_url": "https://example.com/a"})
    second = client.post("/api/links", json={"long_url": "https://example.com/b"})
    assert first.status_code == 201
    assert second.status_code == 201
    listed = client.get("/api/links")
    assert listed.status_code == 200
    assert [item["slug"] for item in listed.json()] == [
        second.json()["slug"],
        first.json()["slug"],
    ]


def test_clicks_for_missing_slug_are_not_found(client: TestClient) -> None:
    response = client.get("/api/links/missing-slug/clicks")
    assert response.status_code == 404
    assert response.json()["detail"] == "Link not found"


def test_redirect_sends_browser_to_long_url(client: TestClient) -> None:
    long_url = "https://example.com/a"
    created = client.post("/api/links", json={"long_url": long_url})
    assert created.status_code == 201
    response = client.get(f"/{created.json()['slug']}")
    assert response.status_code == 302
    assert response.headers["location"] == long_url


def test_redirect_updates_click_count_and_last_clicked(client: TestClient) -> None:
    created = client.post("/api/links", json={"long_url": "https://example.com/a"})
    slug = created.json()["slug"]
    first = client.get(f"/{slug}")
    assert first.status_code == 302
    listed = client.get("/api/links").json()
    match = next(item for item in listed if item["slug"] == slug)
    assert match["click_count"] == 1
    assert match["last_clicked_at"] is not None
    first_clicked = datetime.fromisoformat(match["last_clicked_at"])
    second = client.get(f"/{slug}")
    assert second.status_code == 302
    listed = client.get("/api/links").json()
    match = next(item for item in listed if item["slug"] == slug)
    assert match["click_count"] == 2
    second_clicked = datetime.fromisoformat(match["last_clicked_at"])
    assert second_clicked >= first_clicked


def test_redirect_records_ip_and_user_agent(client: TestClient) -> None:
    created = client.post("/api/links", json={"long_url": "https://example.com/a"})
    slug = created.json()["slug"]
    response = client.get(f"/{slug}", headers={"User-Agent": "pytest-agent"})
    assert response.status_code == 302
    clicks = client.get(f"/api/links/{slug}/clicks")
    assert clicks.status_code == 200
    assert clicks.json() == [
        {"ip_address": "testclient", "user_agent": "pytest-agent"}
    ]


def test_missing_user_agent_is_stored_as_empty_string(client: TestClient) -> None:
    created = client.post("/api/links", json={"long_url": "https://example.com/a"})
    slug = created.json()["slug"]
    request = client.build_request("GET", f"/{slug}")
    request.headers.pop("user-agent", None)
    response = client.send(request)
    assert response.status_code == 302
    clicks = client.get(f"/api/links/{slug}/clicks").json()
    assert clicks == [{"ip_address": "testclient", "user_agent": ""}]


def test_unknown_slug_does_not_record_click(client: TestClient) -> None:
    created = client.post("/api/links", json={"long_url": "https://example.com/a"})
    slug = created.json()["slug"]
    before = _click_row_count()
    response = client.get("/missing-slug")
    assert response.status_code == 404
    assert response.json()["detail"] == "Link not found"
    assert "location" not in response.headers
    assert _click_row_count() == before
    listed = client.get("/api/links").json()
    match = next(item for item in listed if item["slug"] == slug)
    assert match["click_count"] == 0
    assert match["last_clicked_at"] is None


def test_database_error_does_not_redirect(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    created = client.post("/api/links", json={"long_url": "https://example.com/a"})
    assert created.status_code == 201
    slug = created.json()["slug"]

    def fail(slug: str, ip_address: str, user_agent: str) -> str:
        raise psycopg.OperationalError("database unavailable")

    monkeypatch.setattr("app.routers.redirect.open_link", fail)
    response = client.get(f"/{slug}")
    assert response.status_code == 500
    assert response.json()["detail"] == "Database error"
    assert "location" not in response.headers
    listed = client.get("/api/links").json()
    match = next(item for item in listed if item["slug"] == slug)
    assert match["click_count"] == 0
    assert _click_row_count() == 0


@pytest.mark.parametrize(
    "long_url",
    ["", "example.com", "javascript:", "ftp://example.com", "/relative"],
)
def test_rejects_unusable_long_url(client: TestClient, long_url: str) -> None:
    before = _link_count()
    response = client.post("/api/links", json={"long_url": long_url})
    assert response.status_code == 422
    assert _link_count() == before


def test_rejects_url_longer_than_2048_characters(client: TestClient) -> None:
    long_url = "https://example.com/" + ("a" * (2049 - len("https://example.com/")))
    assert len(long_url) == 2049
    before = _link_count()
    response = client.post("/api/links", json={"long_url": long_url})
    assert response.status_code == 422
    assert _link_count() == before


def test_accepts_https_url(client: TestClient) -> None:
    before = _link_count()
    response = client.post("/api/links", json={"long_url": "https://example.com/ok"})
    assert response.status_code == 201
    assert response.json()["long_url"] == "https://example.com/ok"
    assert _link_count() == before + 1


def test_accepts_http_url(client: TestClient) -> None:
    response = client.post("/api/links", json={"long_url": "http://example.com/ok"})
    assert response.status_code == 201
    assert response.json()["long_url"] == "http://example.com/ok"


def test_accepts_url_of_2048_characters(client: TestClient) -> None:
    long_url = "https://example.com/" + ("a" * (2048 - len("https://example.com/")))
    assert len(long_url) == 2048
    response = client.post("/api/links", json={"long_url": long_url})
    assert response.status_code == 201


def test_links_slug_has_unique_index(client: TestClient) -> None:
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        row = conn.execute(
            """
            SELECT indexdef
            FROM pg_indexes
            WHERE schemaname = 'public'
              AND tablename = 'links'
              AND indexname = 'links_slug_idx'
            """
        ).fetchone()
    assert row is not None
    indexdef = str(row[0])
    assert "UNIQUE" in indexdef.upper()
    assert "(slug)" in indexdef


@pytest.mark.parametrize("reserved", ["api", "docs", "redoc"])
def test_skips_reserved_slug(client: TestClient, reserved: str) -> None:
    target = _decode(reserved)
    assert encode(target) == reserved
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute("SELECT setval('links_id_seq', %s, false)", (target,))
    response = client.post("/api/links", json={"long_url": "https://example.com/reserved"})
    assert response.status_code == 201
    body = response.json()
    assert body["slug"] == encode(target + 1)
    assert body["slug"] != reserved
    assert _link_id(body["slug"]) == target + 1
