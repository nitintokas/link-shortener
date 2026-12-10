-- Postgres schema for the URL shortener (dev API via Docker).

CREATE SEQUENCE IF NOT EXISTS links_id_seq AS bigint START WITH 1;

CREATE TABLE IF NOT EXISTS links (
    id bigint PRIMARY KEY,
    slug text NOT NULL,
    long_url text NOT NULL,
    click_count integer NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL,
    last_clicked_at timestamptz NULL
);

CREATE TABLE IF NOT EXISTS link_clicks (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    link_id bigint NOT NULL REFERENCES links(id),
    ip_address text NOT NULL,
    user_agent text NOT NULL
);

CREATE INDEX IF NOT EXISTS link_clicks_link_id_idx ON link_clicks (link_id);

CREATE UNIQUE INDEX IF NOT EXISTS links_slug_idx ON links (slug);