import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.routes import agent, chat, documents
from app.core.logging import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting AI-Powered Knowledge & Execution API")
    yield
    logger.info("Shutting down API")


def create_app() -> FastAPI:
    app = FastAPI(
        title="AI-Powered Knowledge & Execution API",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.include_router(documents.router)
    app.include_router(chat.router)
    app.include_router(agent.router)

    @app.get("/health", tags=["Health"])
    async def health_check():
        return {"status": "ok"}

    return app


app = create_app()