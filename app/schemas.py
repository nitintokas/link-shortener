from datetime import datetime

from pydantic import BaseModel


class LinkCreate(BaseModel):
    long_url: str


class LinkResponse(BaseModel):
    slug: str
    short_url: str
    long_url: str
    click_count: int
    created_at: datetime
    last_clicked_at: datetime | None


class ClickResponse(BaseModel):
    ip_address: str
    user_agent: str
