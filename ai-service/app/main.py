import logging
from contextlib import asynccontextmanager
from threading import BoundedSemaphore
from fastapi import FastAPI
from app.api.error_handlers import (
    register_exception_handlers,
)
from app.api.routes import generation, health, recommendations
from app.core.config import get_settings
from app.services.composers.editorial_renderer import EditorialRenderer
from app.services.knowledge_loader import get_knowledge_loader
from app.services.template_manager import TemplateManager


logger = logging.getLogger(__name__)

APP_VERSION = "0.1.0"


@asynccontextmanager
async def lifespan(app: FastAPI):

    settings = get_settings()

    if (
        settings.ai_service_api_key is None
        or not settings.ai_service_api_key
        .get_secret_value().strip()
    ):
        raise RuntimeError(
            "AI_SERVICE_API_KEY must be configured."
        )

    # Validate local poster assets before serving requests.
    TemplateManager().validate_assets()
    EditorialRenderer().validate_assets()
    get_knowledge_loader().load()

    app.state.generation_limiter = BoundedSemaphore(
        settings.api_max_concurrent_generations
    )

    logger.info("JAVARA AI Service started.")

    yield

    logger.info("JAVARA AI Service stopped.")


def create_app() -> FastAPI:

    settings = get_settings()

    application = FastAPI(
        title="JAVARA AI Service",
        description=(
            "REST API for JAVARA event caption and poster generation "
            "and product recommendations."
        ),
        version=APP_VERSION,
        lifespan=lifespan,
        docs_url=(
            "/docs"
            if settings.api_docs_enabled
            else None
        ),
        redoc_url=(
            "/redoc"
            if settings.api_docs_enabled
            else None
        ),
        openapi_url=(
            "/openapi.json"
            if settings.api_docs_enabled
            else None
        ),
    )

    register_exception_handlers(application)

    application.include_router(health.router)
    application.include_router(generation.router)
    application.include_router(recommendations.router)

    return application


app = create_app()
