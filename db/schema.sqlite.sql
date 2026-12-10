-- SQLite schema for pytest (db/test.db). Same logical diagram as schema.sql.

CREATE TABLE IF NOT EXISTS links_id_seq (
    next_id INTEGER NOT NULL
);

INSERT INTO links_id_seq (next_id) VALUES (1);

CREATE TABLE IF NOT EXISTS links (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL,
    long_url TEXT NOT NULL,
    click_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    last_clicked_at TEXT NULL
);

CREATE TABLE IF NOT EXISTS link_clicks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    link_id INTEGER NOT NULL REFERENCES links(id),
    ip_address TEXT NOT NULL,
    user_agent TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS link_clicks_link_id_idx ON link_clicks (link_id);

CREATE UNIQUE INDEX IF NOT EXISTS links_slug_idx ON links (slug);