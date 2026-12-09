import os

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://blink:blink@localhost:5432/blink",
)
PUBLIC_HOST = os.environ.get("PUBLIC_HOST", "localhost")
PUBLIC_PORT = int(os.environ.get("PUBLIC_PORT", "8000"))
