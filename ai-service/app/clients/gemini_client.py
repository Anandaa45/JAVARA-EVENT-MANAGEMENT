import time
from collections.abc import Callable
from typing import TypeVar

import httpx

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from app.core.config import Settings, get_settings

from app.core.exceptions import (
    GeminiError,
    GeminiAuthenticationError,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiResponseError,
    GeminiRequestError,
    GeminiUnavailableError,
    GeminiConnectionError,
)

from app.schemas.generation import (
    TokenUsage,
    GenerationResult,
    StructuredGenerationResult,
    TokenCountResult,
)


T = TypeVar("T", bound=BaseModel)
R = TypeVar("R")


class GeminiClient:
    """Reusable client for Google Gemini API."""

    def __init__(
        self,
        settings: Settings | None = None,
        client: genai.Client | None = None,
    ):

        self.settings = (
            settings
            if settings is not None
            else get_settings()
        )

        self._owns_client = client is None
        self._closed = False

        self._client = (
            client
            if client is not None
            else genai.Client(
                api_key=(
                    self.settings
                    .gemini_api_key
                    .get_secret_value()
                ),
                http_options=types.HttpOptions(
                    timeout=int(
                        self.settings
                        .gemini_timeout_seconds * 1000
                    ),
                    retry_options=types.HttpRetryOptions(
                        attempts=1,
                    ),
                ),
            )
        )

    @property
    def model(self) -> str:

        return self.settings.gemini_model

    def _ensure_open(self) -> None:

        if self._closed:
            raise GeminiRequestError(
                "Gemini client is already closed."
            )

    def _validate_prompt(
        self,
        prompt: str,
    ) -> None:

        if not isinstance(prompt, str):
            raise GeminiRequestError(
                "Prompt must be a string."
            )

        if not prompt.strip():
            raise GeminiRequestError(
                "Prompt must not be empty."
            )

    @staticmethod
    def _map_api_error(
        error: errors.APIError,
    ) -> GeminiError:

        code = error.code

        if code in (401, 403):

            return GeminiAuthenticationError(
                "Gemini authentication failed."
            )

        if code == 429:

            return GeminiRateLimitError(
                "Gemini rate limit or quota exceeded."
            )

        if code == 408:

            return GeminiTimeoutError(
                "Gemini request timed out."
            )

        if code in (500, 502, 503, 504):

            return GeminiUnavailableError(
                f"Gemini temporarily unavailable ({code})."
            )

        if code in (400, 404):

            return GeminiRequestError(
                f"Invalid Gemini request ({code})."
            )

        return GeminiError(
            f"Gemini API request failed ({code})."
        )

    @staticmethod
    def _is_retryable(
        error: GeminiError,
    ) -> bool:

        return isinstance(
            error,
            (
                GeminiRateLimitError,
                GeminiTimeoutError,
                GeminiUnavailableError,
                GeminiConnectionError,
            ),
        )

    def _execute_with_retry(
        self,
        operation: Callable[[], R],
    ) -> tuple[R, int]:

        self._ensure_open()

        max_attempts = (
            self.settings.gemini_max_retries + 1
        )

        for attempt in range(
            1,
            max_attempts + 1,
        ):

            try:

                result = operation()

                return result, attempt

            except errors.APIError as error:

                mapped_error = self._map_api_error(
                    error
                )

            except (
                httpx.TimeoutException,
                TimeoutError,
            ):

                mapped_error = GeminiTimeoutError(
                    "Gemini request timed out."
                )

            except httpx.TransportError:

                mapped_error = GeminiConnectionError(
                    "Connection to Gemini failed."
                )

            if (
                not self._is_retryable(mapped_error)
                or attempt >= max_attempts
            ):

                raise mapped_error from None

            delay = (
                self.settings
                .gemini_retry_delay_seconds
                * (2 ** (attempt - 1))
            )

            time.sleep(delay)

        raise GeminiError(
            "Gemini retry execution failed."
        )

    @staticmethod
    def _extract_usage(
        response,
    ) -> TokenUsage:

        metadata = getattr(
            response,
            "usage_metadata",
            None,
        )

        if metadata is None:

            return TokenUsage()

        return TokenUsage(
            input_tokens=getattr(
                metadata,
                "prompt_token_count",
                None,
            ),
            output_tokens=getattr(
                metadata,
                "candidates_token_count",
                None,
            ),
            thinking_tokens=getattr(
                metadata,
                "thoughts_token_count",
                None,
            ),
            total_tokens=getattr(
                metadata,
                "total_token_count",
                None,
            ),
        )

    @staticmethod
    def _extract_finish_reason(
        response,
    ) -> str | None:

        candidates = getattr(
            response,
            "candidates",
            None,
        )

        if not candidates:

            return None

        reason = getattr(
            candidates[0],
            "finish_reason",
            None,
        )

        if reason is None:

            return None

        return str(
            getattr(reason, "value", reason)
        )

    def _build_result(
        self,
        response,
        latency_ms: float,
        attempts: int,
    ) -> GenerationResult:

        finish_reason = (
            self._extract_finish_reason(response)
        )

        if (
            finish_reason is not None
            and finish_reason != "STOP"
        ):

            raise GeminiResponseError(
                "Gemini generation did not finish "
                f"normally: {finish_reason}."
            )

        text = getattr(
            response,
            "text",
            None,
        )

        if not isinstance(text, str):

            raise GeminiResponseError(
                "Gemini returned no text response."
            )

        if not text.strip():

            raise GeminiResponseError(
                "Gemini returned an empty response."
            )

        return GenerationResult(
            text=text.strip(),
            model=self.model,
            usage=self._extract_usage(response),
            latency_ms=round(latency_ms, 2),
            attempts=attempts,
            finish_reason=finish_reason,
        )

    def generate_text(
        self,
        prompt: str,
        *,
        system_instruction: str | None = None,
        temperature: float | None = None,
        max_output_tokens: int | None = None,
    ) -> GenerationResult:

        self._ensure_open()
        self._validate_prompt(prompt)

        config = self._build_config(
            system_instruction=system_instruction,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        )

        started_at = time.perf_counter()

        response, attempts = (
            self._execute_with_retry(
                lambda: (
                    self._client.models.generate_content(
                        model=self.model,
                        contents=prompt,
                        config=config,
                    )
                )
            )
        )

        latency_ms = (
            time.perf_counter() - started_at
        ) * 1000

        return self._build_result(
            response=response,
            latency_ms=latency_ms,
            attempts=attempts,
        )

    def _build_config(
        self,
        *,
        system_instruction: str | None = None,
        temperature: float | None = None,
        max_output_tokens: int | None = None,
        **extra,
    ) -> types.GenerateContentConfig:

        selected_temperature = (
            self.settings.gemini_temperature
            if temperature is None
            else temperature
        )

        selected_max_tokens = (
            self.settings.gemini_max_output_tokens
            if max_output_tokens is None
            else max_output_tokens
        )

        if not 0 <= selected_temperature <= 2:

            raise GeminiRequestError(
                "Temperature must be between 0 and 2."
            )

        if selected_max_tokens <= 0:

            raise GeminiRequestError(
                "Max output tokens must be positive."
            )

        return types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=selected_temperature,
            max_output_tokens=selected_max_tokens,
            **extra,
        )

    def generate_structured(
        self,
        prompt: str,
        response_schema: type[T],
        *,
        system_instruction: str | None = None,
        temperature: float | None = None,
        max_output_tokens: int | None = None,
    ) -> StructuredGenerationResult[T]:

        self._ensure_open()
        self._validate_prompt(prompt)

        config = self._build_config(
            system_instruction=system_instruction,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            response_mime_type="application/json",
            response_json_schema=(
                response_schema.model_json_schema()
            ),
        )

        started_at = time.perf_counter()

        response, attempts = (
            self._execute_with_retry(
                lambda: (
                    self._client.models.generate_content(
                        model=self.model,
                        contents=prompt,
                        config=config,
                    )
                )
            )
        )

        latency_ms = (
            time.perf_counter() - started_at
        ) * 1000

        result = self._build_result(
            response=response,
            latency_ms=latency_ms,
            attempts=attempts,
        )

        try:

            data = response_schema.model_validate_json(
                result.text
            )

        except ValidationError:

            raise GeminiResponseError(
                "Gemini returned invalid structured data."
            ) from None

        return StructuredGenerationResult[T](
            **result.model_dump(),
            data=data,
        )

    def count_tokens(
        self,
        prompt: str,
    ) -> TokenCountResult:

        self._ensure_open()
        self._validate_prompt(prompt)

        started_at = time.perf_counter()

        response, _ = self._execute_with_retry(
            lambda: self._client.models.count_tokens(
                model=self.model,
                contents=prompt,
            )
        )

        latency_ms = (
            time.perf_counter() - started_at
        ) * 1000

        total_tokens = getattr(
            response,
            "total_tokens",
            None,
        )

        if total_tokens is None or total_tokens < 0:

            raise GeminiResponseError(
                "Gemini returned an invalid token count."
            )

        return TokenCountResult(
            model=self.model,
            total_tokens=total_tokens,
            latency_ms=round(latency_ms, 2),
        )

    def close(self) -> None:

        if self._closed:

            return

        if self._owns_client:

            self._client.close()

        self._closed = True

    def __enter__(self):

        self._ensure_open()

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):

        self.close()
