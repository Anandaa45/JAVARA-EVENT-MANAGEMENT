import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.exceptions import (
    ConfigurationError,
    GeminiAuthenticationError,
    GeminiConnectionError,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiUnavailableError,
    ImageAuthenticationError,
    ImageRateLimitError,
    ImageTimeoutError,
    ImageUnavailableError,
    JavaraAIError,
    ProviderError,
)
from app.schemas.api import ErrorDetail, ErrorResponse


logger = logging.getLogger(__name__)


def error_response(
    status_code: int,
    code: str,
    message: str,
    headers: dict[str, str] | None = None,
) -> JSONResponse:

    response = ErrorResponse(
        error=ErrorDetail(
            code=code,
            message=message,
        )
    )

    return JSONResponse(
        status_code=status_code,
        content=response.model_dump(mode="json"),
        headers=headers,
    )


async def http_exception_handler(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:

    if isinstance(exc.detail, dict):
        code = exc.detail.get("code", "HTTP_ERROR")
        message = exc.detail.get(
            "message",
            "Request failed.",
        )
    else:
        code = "HTTP_ERROR"
        message = str(exc.detail)

    return error_response(
        status_code=exc.status_code,
        code=code,
        message=message,
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    messages = []

    for error in exc.errors():
        location = ".".join(
            str(part)
            for part in error["loc"]
        )

        messages.append(
            f"{location}: {error['msg']}"
        )

    return error_response(
        status_code=422,
        code="VALIDATION_ERROR",
        message="; ".join(messages),
    )


async def ai_exception_handler(
    request: Request,
    exc: JavaraAIError,
) -> JSONResponse:

    logger.warning(
        "AI service error: %s",
        type(exc).__name__,
    )

    if isinstance(
        exc,
        (
            GeminiRateLimitError,
            ImageRateLimitError,
        ),
    ):
        return error_response(
            status_code=429,
            code="PROVIDER_RATE_LIMIT",
            message="AI provider rate limit exceeded.",
        )

    if isinstance(
        exc,
        (
            GeminiTimeoutError,
            ImageTimeoutError,
        ),
    ):
        return error_response(
            status_code=504,
            code="PROVIDER_TIMEOUT",
            message="AI provider request timed out.",
        )

    if isinstance(
        exc,
        (
            GeminiUnavailableError,
            GeminiConnectionError,
            ImageUnavailableError,
        ),
    ):
        return error_response(
            status_code=503,
            code="PROVIDER_UNAVAILABLE",
            message="AI provider is temporarily unavailable.",
        )

    if isinstance(
        exc,
        (
            ConfigurationError,
            GeminiAuthenticationError,
            ImageAuthenticationError,
        ),
    ):
        return error_response(
            status_code=503,
            code="SERVICE_CONFIGURATION_ERROR",
            message="AI service configuration is unavailable.",
        )

    if isinstance(exc, ProviderError):
        return error_response(
            status_code=502,
            code="PROVIDER_ERROR",
            message="AI provider could not complete the request.",
        )

    return error_response(
        status_code=500,
        code="AI_SERVICE_ERROR",
        message="AI generation failed.",
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:

    logger.error(
        "Unexpected error at %s: %s",
        request.url.path,
        type(exc).__name__,
    )

    return error_response(
        status_code=500,
        code="INTERNAL_SERVER_ERROR",
        message="An unexpected internal error occurred.",
    )


def register_exception_handlers(
    app: FastAPI,
) -> None:

    app.add_exception_handler(
        HTTPException,
        http_exception_handler,
    )

    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    app.add_exception_handler(
        JavaraAIError,
        ai_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        unexpected_exception_handler,
    )
