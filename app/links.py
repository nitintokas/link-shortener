from typing import Any
from urllib.parse import urlparse

from app.base62 import encode
from app.db import DbConnection, connection, is_sqlite

RESERVED_SLUGS = frozenset({"api", "docs", "redoc", "openapi.json"})
MAX_LONG_URL_LENGTH = 2048


def is_usable_long_url(long_url: str) -> bool:
    if not long_url or len(long_url) > MAX_LONG_URL_LENGTH:
        return False
    try:
        parsed = urlparse(long_url)
        host = parsed.hostname
    except ValueError:
        return False
    return parsed.scheme.lower() in {"http", "https"} and bool(host)


def create_link(long_url: str) -> dict[str, Any]:
    with connection() as conn:
        link_id, slug = _allocate_slug(conn)
        row = conn.execute(
            """
            INSERT INTO links (id, slug, long_url, created_at)
            VALUES (%s, %s, %s, CURRENT_TIMESTAMP)
            RETURNING slug, long_url, click_count, created_at, last_clicked_at
            """,
            (link_id, slug, long_url),
        ).fetchone()
        if row is None:
            raise RuntimeError("insert did not return a link")
        return row


def list_links() -> list[dict[str, Any]]:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT slug, long_url, click_count, created_at, last_clicked_at
            FROM links
            ORDER BY id DESC
            """
        ).fetchall()
        return list(rows)


def open_link(slug: str, ip_address: str, user_agent: str) -> str | None:
    with connection() as conn:
        row = conn.execute(
            """
            UPDATE links
            SET click_count = click_count + 1,
                last_clicked_at = CURRENT_TIMESTAMP
            WHERE slug = %s
            RETURNING id, long_url
            """,
            (slug,),
        ).fetchone()
        if row is None:
            return None
        conn.execute(
            """
            INSERT INTO link_clicks (link_id, ip_address, user_agent)
            VALUES (%s, %s, %s)
            """,
            (row["id"], ip_address, user_agent),
        )
        return str(row["long_url"])


def list_clicks(slug: str) -> list[dict[str, Any]] | None:
    with connection() as conn:
        link = conn.execute(
            "SELECT id FROM links WHERE slug = %s",
            (slug,),
        ).fetchone()
        if link is None:
            return None
        rows = conn.execute(
            """
            SELECT ip_address, user_agent
            FROM link_clicks
            WHERE link_id = %s
            ORDER BY id ASC
            """,
            (link["id"],),
        ).fetchall()
        return list(rows)


def _allocate_slug(conn: DbConnection) -> tuple[int, str]:
    while True:
        link_id = _next_link_id(conn)
        slug = encode(link_id)
        if slug not in RESERVED_SLUGS:
            return link_id, slug


def _next_link_id(conn: DbConnection) -> int:
    if is_sqlite():
        row = conn.execute(
            """
            UPDATE links_id_seq
            SET next_id = next_id + 1
            RETURNING next_id - 1 AS id
            """
        ).fetchone()
    else:
        row = conn.execute("SELECT nextval('links_id_seq') AS id").fetchone()
    if row is None:
        raise RuntimeError("could not allocate link id")
    return int(row["id"])


def set_next_link_id(conn: DbConnection, link_id: int) -> None:
    if is_sqlite():
        conn.execute("UPDATE links_id_seq SET next_id = %s", (link_id,))
    else:
        conn.execute("SELECT setval('links_id_seq', %s, false)", (link_id,))