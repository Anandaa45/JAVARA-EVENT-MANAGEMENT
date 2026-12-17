from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import httpx
import pytest

from google.genai import errors
from pydantic import BaseModel

from app.clients.gemini_client import GeminiClient

from app.core.config import Settings

from app.core.exceptions import (
    GeminiAuthenticationError,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiResponseError,
    GeminiRequestError,
    GeminiUnavailableError,
    GeminiConnectionError,
)

from app.schemas.generation import (
    GenerationResult,
    StructuredGenerationResult,
    TokenCountResult,
)


class SampleOutput(BaseModel):

    caption: str


@pytest.fixture
def settings(monkeypatch):

    for field_name in Settings.model_fields:

        monkeypatch.delenv(
            field_name.upper(),
            raising=False,
        )

        monkeypatch.delenv(
            field_name.lower(),
            raising=False,
        )

    return Settings(
        _env_file=None,
        gemini_api_key="dummy-api-key",
        gemini_model="test-model",
        gemini_temperature=0.7,
        gemini_max_retries=2,
        gemini_retry_delay_seconds=2,
    )


@pytest.fixture
def sdk():

    return MagicMock()


@pytest.fixture
def client(settings, sdk):

    return GeminiClient(
        settings=settings,
        client=sdk,
    )


@pytest.fixture(autouse=True)
def mock_sleep():

    with patch(
        "app.clients.gemini_client.time.sleep"
    ) as sleep:

        yield sleep


def make_response(
    text="Generated JAVARA caption.",
    finish_reason="STOP",
    include_usage=True,
):

    usage = (
        SimpleNamespace(
            prompt_token_count=100,
            candidates_token_count=50,
            thoughts_token_count=20,
            total_token_count=170,
        )
        if include_usage
        else None
    )

    return SimpleNamespace(
        text=text,
        usage_metadata=usage,
        candidates=[
            SimpleNamespace(
                finish_reason=finish_reason
            )
        ],
    )


def make_api_error(code):

    return errors.APIError(
        code,
        {
            "error": {
                "code": code,
                "message": "Simulated API error",
            }
        },
    )


def test_client_creation(client):

    assert client.model == "test-model"


def test_generate_text(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response()
    )

    result = client.generate_text(
        "Generate a caption."
    )

    assert isinstance(result, GenerationResult)

    assert result.text == "Generated JAVARA caption."

    assert result.model == "test-model"

    assert result.provider == "gemini"


def test_generation_configuration(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response()
    )

    client.generate_text(
        "Test prompt",
        system_instruction="Test instruction",
    )

    kwargs = (
        sdk.models.generate_content.call_args.kwargs
    )

    config = kwargs["config"]

    assert kwargs["model"] == "test-model"

    assert kwargs["contents"] == "Test prompt"

    assert config.temperature == 0.7

    assert config.system_instruction == (
        "Test instruction"
    )


def test_generation_overrides(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response()
    )

    client.generate_text(
        "Test prompt",
        temperature=0.0,
        max_output_tokens=256,
    )

    config = (
        sdk.models.generate_content
        .call_args.kwargs["config"]
    )

    assert config.temperature == 0.0

    assert config.max_output_tokens == 256


def test_token_usage_extraction(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response()
    )

    result = client.generate_text("Test prompt")

    assert result.usage.input_tokens == 100

    assert result.usage.output_tokens == 50

    assert result.usage.thinking_tokens == 20

    assert result.usage.total_tokens == 170


def test_missing_usage_metadata(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response(include_usage=False)
    )

    result = client.generate_text("Test prompt")

    assert result.usage.input_tokens is None

    assert result.usage.total_tokens is None


def test_latency_and_attempts(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response()
    )

    result = client.generate_text("Test prompt")

    assert result.latency_ms >= 0

    assert result.attempts == 1


def test_finish_reason(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response()
    )

    result = client.generate_text("Test prompt")

    assert result.finish_reason == "STOP"


@pytest.mark.parametrize(
    "prompt",
    ["", "   "],
)
def test_empty_prompt(client, sdk, prompt):

    with pytest.raises(GeminiRequestError):

        client.generate_text(prompt)

    sdk.models.generate_content.assert_not_called()


@pytest.mark.parametrize(
    "text",
    [None, "", "   "],
)
def test_empty_response(client, sdk, text):

    sdk.models.generate_content.return_value = (
        make_response(text=text)
    )

    with pytest.raises(GeminiResponseError):

        client.generate_text("Test prompt")


@pytest.mark.parametrize(
    "reason",
    ["MAX_TOKENS", "SAFETY"],
)
def test_abnormal_finish_reason(
    client,
    sdk,
    reason,
):

    sdk.models.generate_content.return_value = (
        make_response(finish_reason=reason)
    )

    with pytest.raises(GeminiResponseError):

        client.generate_text("Test prompt")


def test_structured_generation(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response(
            text='{"caption": "Test caption"}'
        )
    )

    result = client.generate_structured(
        prompt="Generate caption",
        response_schema=SampleOutput,
    )

    assert isinstance(
        result,
        StructuredGenerationResult,
    )

    assert isinstance(
        result.data,
        SampleOutput,
    )

    assert result.data.caption == "Test caption"


def test_structured_configuration(client, sdk):

    sdk.models.generate_content.return_value = (
        make_response(
            text='{"caption": "Test caption"}'
        )
    )

    client.generate_structured(
        "Test prompt",
        SampleOutput,
    )

    config = (
        sdk.models.generate_content
        .call_args.kwargs["config"]
    )

    assert config.response_mime_type == (
        "application/json"
    )

    assert config.response_json_schema == (
    SampleOutput.model_json_schema()
)

    assert config.response_schema is None


@pytest.mark.parametrize(
    "text",
    [
        "Invalid JSON",
        '{"wrong_field": "value"}',
    ],
)
def test_invalid_structured_response(
    client,
    sdk,
    text,
):

    sdk.models.generate_content.return_value = (
        make_response(text=text)
    )

    with pytest.raises(GeminiResponseError):

        client.generate_structured(
            "Test prompt",
            SampleOutput,
        )


def test_count_tokens(client, sdk):

    sdk.models.count_tokens.return_value = (
        SimpleNamespace(total_tokens=120)
    )

    result = client.count_tokens("Test prompt")

    assert isinstance(result, TokenCountResult)

    assert result.total_tokens == 120

    assert result.model == "test-model"


def test_invalid_token_count(client, sdk):

    sdk.models.count_tokens.return_value = (
        SimpleNamespace(total_tokens=None)
    )

    with pytest.raises(GeminiResponseError):

        client.count_tokens("Test prompt")


@pytest.mark.parametrize(
    "code",
    [401, 403],
)
def test_authentication_error(
    client,
    sdk,
    code,
    mock_sleep,
):

    sdk.models.generate_content.side_effect = (
        make_api_error(code)
    )

    with pytest.raises(
        GeminiAuthenticationError
    ):

        client.generate_text("Test prompt")

    assert (
        sdk.models.generate_content.call_count == 1
    )

    mock_sleep.assert_not_called()


@pytest.mark.parametrize(
    "code",
    [400, 404],
)
def test_request_error(
    client,
    sdk,
    code,
):

    sdk.models.generate_content.side_effect = (
        make_api_error(code)
    )

    with pytest.raises(GeminiRequestError):

        client.generate_text("Test prompt")

    assert (
        sdk.models.generate_content.call_count == 1
    )


def test_rate_limit_retry_success(
    client,
    sdk,
    mock_sleep,
):

    sdk.models.generate_content.side_effect = [
        make_api_error(429),
        make_response(),
    ]

    result = client.generate_text("Test prompt")

    assert result.attempts == 2

    mock_sleep.assert_called_once_with(2)


def test_rate_limit_retry_exhausted(
    client,
    sdk,
    mock_sleep,
):

    sdk.models.generate_content.side_effect = (
        make_api_error(429)
    )

    with pytest.raises(GeminiRateLimitError):

        client.generate_text("Test prompt")

    assert (
        sdk.models.generate_content.call_count == 3
    )

    delays = [
        call.args[0]
        for call in mock_sleep.call_args_list
    ]

    assert delays == [2, 4]


def test_server_error_retry_success(
    client,
    sdk,
):

    sdk.models.generate_content.side_effect = [
        make_api_error(503),
        make_response(),
    ]

    result = client.generate_text("Test prompt")

    assert result.attempts == 2


def test_server_error_retry_exhausted(
    client,
    sdk,
):

    sdk.models.generate_content.side_effect = (
        make_api_error(503)
    )

    with pytest.raises(
        GeminiUnavailableError
    ):

        client.generate_text("Test prompt")


def test_timeout_retry_success(
    client,
    sdk,
):

    sdk.models.generate_content.side_effect = [
        httpx.ReadTimeout("Simulated timeout"),
        make_response(),
    ]

    result = client.generate_text("Test prompt")

    assert result.attempts == 2


def test_timeout_retry_exhausted(
    client,
    sdk,
):

    sdk.models.generate_content.side_effect = (
        httpx.ReadTimeout("Simulated timeout")
    )

    with pytest.raises(GeminiTimeoutError):

        client.generate_text("Test prompt")


def test_connection_error(client, sdk):

    sdk.models.generate_content.side_effect = (
        httpx.ConnectError("Simulated error")
    )

    with pytest.raises(GeminiConnectionError):

        client.generate_text("Test prompt")


def test_injected_client_ownership(
    client,
    sdk,
):

    client.close()

    sdk.close.assert_not_called()


def test_closed_client(client):

    client.close()

    with pytest.raises(GeminiRequestError):

        client.generate_text("Test prompt")


def test_context_manager(settings):

    with patch(
        "app.clients.gemini_client.genai.Client"
    ) as factory:

        with GeminiClient(
            settings=settings
        ) as client:

            assert client.model == "test-model"

        factory.return_value.close.assert_called_once()


def test_close_is_idempotent(settings):

    with patch(
        "app.clients.gemini_client.genai.Client"
    ) as factory:

        client = GeminiClient(
            settings=settings
        )

        client.close()
        client.close()

        factory.return_value.close.assert_called_once()


def test_timeout_configuration(settings):

    with patch(
        "app.clients.gemini_client.genai.Client"
    ) as factory:

        client = GeminiClient(
            settings=settings
        )

        options = (
            factory.call_args.kwargs["http_options"]
        )

        assert options.timeout == 60000

        assert options.retry_options.attempts == 1

        client.close()


def test_invalid_temperature(client, sdk):

    with pytest.raises(GeminiRequestError):

        client.generate_text(
            "Test prompt",
            temperature=3.0,
        )

    sdk.models.generate_content.assert_not_called()


def test_invalid_max_output_tokens(client, sdk):

    with pytest.raises(GeminiRequestError):

        client.generate_text(
            "Test prompt",
            max_output_tokens=0,
        )

    sdk.models.generate_content.assert_not_called()
