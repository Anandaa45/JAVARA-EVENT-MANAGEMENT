import secrets
from threading import BoundedSemaphore
from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyHeader
from app.core.config import get_settings
from app.services.caption_generator import CaptionGenerator
from app.services.poster_generator import PosterGenerator
from app.services.poster_generator_v2 import PosterGeneratorV2


api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
)


def verify_api_key(
    api_key: str | None = Depends(api_key_header),
) -> None:

    settings = get_settings()

    configured_key = settings.ai_service_api_key

    if (
        configured_key is None
        or not configured_key.get_secret_value().strip()
    ):
        raise HTTPException(
            status_code=503,
            detail={
                "code": "SERVICE_NOT_CONFIGURED",
                "message": "AI service is not configured.",
            },
        )

    expected_key = configured_key.get_secret_value()

    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"),
        expected_key.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=401,
            detail={
                "code": "INVALID_API_KEY",
                "message": "Invalid or missing API key.",
            },
        )


def get_generation_limiter(
    request: Request,
) -> BoundedSemaphore:

    return request.app.state.generation_limiter


def acquire_generation_slot(
    limiter: BoundedSemaphore = Depends(
        get_generation_limiter
    ),
):

    acquired = limiter.acquire(blocking=False)

    if not acquired:
        raise HTTPException(
            status_code=429,
            detail={
                "code": "SERVICE_BUSY",
                "message": (
                    "Another generation is in progress. "
                    "Please try again later."
                ),
            },
            headers={"Retry-After": "10"},
        )

    try:
        yield
    finally:
        limiter.release()


def get_caption_generator() -> CaptionGenerator:
    return CaptionGenerator()


def get_poster_generator() -> PosterGenerator:
    return PosterGenerator()


def get_poster_generator_v2() -> PosterGeneratorV2:
    return PosterGeneratorV2()
