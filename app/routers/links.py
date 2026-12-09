from typing import Any

from fastapi import APIRouter, HTTPException

from app.links import create_link, is_usable_long_url, list_clicks, list_links
from app.schemas import ClickResponse, LinkCreate, LinkResponse
from app.settings import PUBLIC_HOST, PUBLIC_PORT

router = APIRouter()


def _link_response(row: dict[str, Any]) -> LinkResponse:
    return LinkResponse(
        slug=row["slug"],
        short_url=f"{PUBLIC_HOST}:{PUBLIC_PORT}/{row['slug']}",
        long_url=row["long_url"],
        click_count=row["click_count"],
        created_at=row["created_at"],
        last_clicked_at=row["last_clicked_at"],
    )


@router.post("/api/links", response_model=LinkResponse, status_code=201)
def post_link(body: LinkCreate) -> LinkResponse:
    if not is_usable_long_url(body.long_url):
        raise HTTPException(
            status_code=422,
            detail=(
                "Long URL must be an http or https URL with a host "
                "and at most 2048 characters"
            ),
        )
    return _link_response(create_link(body.long_url))


@router.get("/api/links", response_model=list[LinkResponse])
def get_links() -> list[LinkResponse]:
    return [_link_response(row) for row in list_links()]


@router.get("/api/links/{slug}/clicks", response_model=list[ClickResponse])
def get_clicks(slug: str) -> list[ClickResponse]:
    rows = list_clicks(slug)
    if rows is None:
        raise HTTPException(status_code=404, detail="Link not found")
    return [
        ClickResponse(ip_address=row["ip_address"], user_agent=row["user_agent"])
        for row in rows
    ]
