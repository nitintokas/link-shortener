from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_schema
from app.routers.links import router as links_router
from app.routers.redirect import router as redirect_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_schema()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(links_router)
app.include_router(redirect_router)
