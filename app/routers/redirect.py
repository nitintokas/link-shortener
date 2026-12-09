import psycopg
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.links import open_link

router = APIRouter()


@router.get("/{slug}")
def redirect_slug(slug: str, request: Request) -> RedirectResponse:
    ip_address = request.client.host if request.client is not None else ""
    user_agent = request.headers.get("user-agent", "")
    try:
        long_url = open_link(slug, ip_address, user_agent)
    except psycopg.Error:
        raise HTTPException(status_code=500, detail="Database error") from None
    if long_url is None:
        raise HTTPException(status_code=404, detail="Link not found")
    return RedirectResponse(url=long_url, status_code=302)
