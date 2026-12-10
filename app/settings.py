import os

DEFAULT_DATABASE_URL = "postgresql://blink:blink@localhost:5432/blink"


def get_database_url() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


PUBLIC_HOST = os.environ.get("PUBLIC_HOST", "localhost")
PUBLIC_PORT = int(os.environ.get("PUBLIC_PORT", "8000"))