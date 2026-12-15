import json
import pytest

from pydantic import SecretStr, ValidationError

from app.core.config import (
    Settings,
    get_settings,
)

from app.core.exceptions import ConfigurationError


DUMMY_API_KEY = "test-gemini-api-key"


@pytest.fixture(autouse=True)
def isolate_environment(monkeypatch):

    for field_name in Settings.model_fields:

        monkeypatch.delenv(
            field_name.upper(),
            raising=False
        )

        monkeypatch.delenv(
            field_name.lower(),
            raising=False
        )

    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


@pytest.fixture
def settings():

    return Settings(
        _env_file=None,
        gemini_api_key=DUMMY_API_KEY,
    )


def test_settings_creation(settings):

    assert settings.app_name == "JAVARA AI Service"

    assert settings.text_provider == "gemini"


def test_default_application_settings(settings):

    assert settings.app_env == "development"
    assert settings.app_port == 8000


def test_default_gemini_settings(settings):

    assert settings.gemini_temperature == 0.7

    assert settings.gemini_max_output_tokens == 4096

    assert settings.gemini_timeout_seconds == 60.0

    assert settings.gemini_max_retries == 2


def test_default_poster_settings(settings):

    assert settings.poster_width == 1080
    assert settings.poster_height == 1440
    assert settings.poster_format == "PNG"


def test_api_key_secret_type(settings):

    assert isinstance(
        settings.gemini_api_key,
        SecretStr
    )


def test_api_key_masking(settings):

    assert str(
        settings.gemini_api_key
    ) == "**********"

    assert DUMMY_API_KEY not in repr(settings)


def test_api_key_retrieval(settings):

    assert (
        settings.gemini_api_key.get_secret_value()
        == DUMMY_API_KEY
    )


def test_missing_api_key():

    with pytest.raises(ValidationError):

        Settings(_env_file=None)


@pytest.mark.parametrize(
    "api_key",
    ["", "   "]
)
def test_empty_api_key(api_key):

    with pytest.raises(ValidationError):

        Settings(
            _env_file=None,
            gemini_api_key=api_key,
        )


@pytest.mark.parametrize(
    "port",
    [0, -1, 65536]
)
def test_invalid_port(port):

    with pytest.raises(ValidationError):

        Settings(
            _env_file=None,
            gemini_api_key=DUMMY_API_KEY,
            app_port=port,
        )


@pytest.mark.parametrize(
    "temperature",
    [-0.1, 2.1]
)
def test_invalid_temperature(temperature):

    with pytest.raises(ValidationError):

        Settings(
            _env_file=None,
            gemini_api_key=DUMMY_API_KEY,
            gemini_temperature=temperature,
        )


def test_invalid_environment():

    with pytest.raises(ValidationError):

        Settings(
            _env_file=None,
            gemini_api_key=DUMMY_API_KEY,
            app_env="unknown",
        )


def test_invalid_poster_width():

    with pytest.raises(ValidationError):

        Settings(
            _env_file=None,
            gemini_api_key=DUMMY_API_KEY,
            poster_width=0,
        )


def test_invalid_retry_count():

    with pytest.raises(ValidationError):

        Settings(
            _env_file=None,
            gemini_api_key=DUMMY_API_KEY,
            gemini_max_retries=-1,
        )


def test_model_normalization():

    settings = Settings(
        _env_file=None,
        gemini_api_key=DUMMY_API_KEY,
        gemini_model="models/gemini-3.8-flash",
    )

    assert (
        settings.gemini_model
        == "gemini-3.8-flash"
    )


def test_empty_model():

    with pytest.raises(ValidationError):

        Settings(
            _env_file=None,
            gemini_api_key=DUMMY_API_KEY,
            gemini_model="",
        )


def test_environment_loading(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_API_KEY",
        DUMMY_API_KEY
    )

    monkeypatch.setenv(
        "APP_PORT",
        "9000"
    )

    settings = Settings(_env_file=None)

    assert settings.app_port == 9000


def test_dotenv_loading(tmp_path):

    env_file = tmp_path / ".env"

    env_file.write_text(
        "GEMINI_API_KEY=test-gemini-api-key\n"
        "APP_PORT=9001\n"
        "GEMINI_TEMPERATURE=0.5\n",
        encoding="utf-8",
    )

    settings = Settings(
        _env_file=env_file
    )

    assert settings.app_port == 9001

    assert settings.gemini_temperature == 0.5


def test_summary_does_not_expose_api_key(settings):

    summary = settings.get_summary()

    serialized = json.dumps(summary)

    assert DUMMY_API_KEY not in serialized

    assert summary["text_generation"][
        "api_key_configured"
    ] is True


def test_optional_image_configuration(settings):

    assert settings.image_provider == ""
    assert settings.image_model == ""

    assert (
        settings.bfl_api_key.get_secret_value()
        == ""
    )


def test_settings_cache(monkeypatch):

    monkeypatch.setitem(
        Settings.model_config,
        "env_file",
        None
    )

    monkeypatch.setenv(
        "GEMINI_API_KEY",
        DUMMY_API_KEY
    )

    first = get_settings()
    second = get_settings()

    assert first is second


def test_configuration_error(monkeypatch):

    monkeypatch.setitem(
        Settings.model_config,
        "env_file",
        None
    )

    with pytest.raises(ConfigurationError):

        get_settings()


def test_unknown_dotenv_field(tmp_path):

    env_file = tmp_path / ".env"

    env_file.write_text(
        "GEMINI_API_KEY=test-gemini-api-key\n"
        "UNKNOWN_FIELD=value\n",
        encoding="utf-8",
    )

    with pytest.raises(ValidationError):

        Settings(_env_file=env_file)
