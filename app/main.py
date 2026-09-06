import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.chat import router as chat_router
from core.logging import setup_logging
from core.settings import settings
from memory.database import initialize_database


setup_logging()

logger = logging.getLogger("dave")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("DAVE is starting...")
    logger.info("Version: %s", settings.version)
    logger.info("Debug mode: %s", settings.debug)

    initialize_database()
    logger.info("Database initialized")

    yield

    logger.info("DAVE is shutting down...")


app = FastAPI(
    title=settings.app_name,
    description=settings.app_full_name,
    version=settings.version,
    lifespan=lifespan,
)


app.include_router(
    chat_router,
    prefix="/api",
)


@app.get("/")
def root():
    logger.info("Root endpoint requested")

    return {
        "name": settings.app_name,
        "full_name": settings.app_full_name,
        "status": "online",
    }


@app.get("/health")
def health():
    logger.info("Health check requested")

    return {
        "status": "healthy",
    }
