from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from app.settings import DATABASE_URL


@contextmanager
def connection() -> Iterator[psycopg.Connection]:
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    else:
        conn.commit()
    finally:
        conn.close()


def init_schema() -> None:
    with connection() as conn:
        conn.execute(
            "CREATE SEQUENCE IF NOT EXISTS links_id_seq AS bigint START WITH 1"
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS links (
                id bigint PRIMARY KEY,
                slug text NOT NULL,
                long_url text NOT NULL,
                click_count integer NOT NULL DEFAULT 0,
                created_at timestamptz NOT NULL,
                last_clicked_at timestamptz NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS link_clicks (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                link_id bigint NOT NULL REFERENCES links(id),
                ip_address text NOT NULL,
                user_agent text NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS link_clicks_link_id_idx
            ON link_clicks (link_id)
            """
        )
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS links_slug_idx ON links (slug)"
        )
