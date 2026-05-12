from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.webhook import (
    router as webhook_router
)

from app.core.config import settings
from app.core.logging import setup_logging

from app.db.init_db import init_db

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):

    await init_db()

    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(
    webhook_router,
    prefix=settings.API_V1_PREFIX
)


@app.get("/health")
async def health_check():

    return {
        "status": "healthy"
    }