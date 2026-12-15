from typing import Generic, TypeVar
from pydantic import BaseModel, Field


T = TypeVar("T", bound=BaseModel)


class TokenUsage(BaseModel):
    """Normalized token usage information."""

    input_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    output_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    thinking_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    total_tokens: int | None = Field(
        default=None,
        ge=0,
    )


class GenerationResult(BaseModel):
    """Normalized text generation result."""

    text: str

    model: str

    provider: str = "gemini"

    usage: TokenUsage = Field(
        default_factory=TokenUsage
    )

    latency_ms: float = Field(ge=0)

    attempts: int = Field(
        default=1,
        ge=1,
    )

    finish_reason: str | None = None


class StructuredGenerationResult(
    GenerationResult,
    Generic[T],
):
    """Generation result with validated data."""

    data: T


class TokenCountResult(BaseModel):
    """Token counting result."""

    model: str

    total_tokens: int = Field(ge=0)

    latency_ms: float = Field(ge=0)
