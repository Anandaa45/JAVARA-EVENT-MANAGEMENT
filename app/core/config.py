from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import (
    Field,
    SecretStr,
    ValidationError,
    field_validator,
)

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)

from app.core.exceptions import ConfigurationError


ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT_DIR / ".env"


class Settings(BaseSettings):
   
    ai_service_api_key: SecretStr | None = None
    api_docs_enabled: bool = True
    api_max_concurrent_generations: int = Field(
        default=1,
        ge=1,
        le=10,
    )

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="forbid",
        hide_input_in_errors=True,
    )

    app_name: str = "JAVARA AI Service"

    app_env: Literal[
        "development",
        "testing",
        "production"
    ] = "development"

    app_host: str = "127.0.0.1"

    app_port: int = Field(
        default=8000,
        ge=1,
        le=65535
    )

    text_provider: Literal["gemini"] = "gemini"

    gemini_api_key: SecretStr

    gemini_model: str = "gemini-3.8-flash"

    gemini_temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0
    )

    gemini_max_output_tokens: int = Field(
        default=4096,
        gt=0
    )

    gemini_timeout_seconds: float = Field(
        default=60.0,
        gt=0
    )

    gemini_max_retries: int = Field(
        default=2,
        ge=0,
        le=5
    )

    gemini_retry_delay_seconds: float = Field(
        default=2.0,
        gt=0
    )

    cloudflare_account_id: str | None = None
    cloudflare_api_token: SecretStr | None = None

    image_timeout_seconds: float = Field(
        default=120.0,
        gt=0,
    )

    image_generation_steps: int = Field(
        default=4,
        ge=1,
        le=8,
    )

    image_provider: str = ""
    image_model: str = ""

    bfl_api_key: SecretStr = SecretStr("")
    openai_api_key: SecretStr = SecretStr("")

    brand_knowledge_version: str = "1.1"
    output_language: Literal["id"] = "id"

    poster_width: int = Field(
        default=1080,
        gt=0
    )

    poster_height: int = Field(
        default=1440,
        gt=0
    )

    poster_format: Literal["PNG"] = "PNG"

    @field_validator("gemini_api_key")
    @classmethod
    def validate_gemini_api_key(
        cls,
        value: SecretStr
    ) -> SecretStr:

        api_key = value.get_secret_value().strip()

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY must not be empty."
            )

        return SecretStr(api_key)

    @field_validator("gemini_model")
    @classmethod
    def validate_gemini_model(
        cls,
        value: str
    ) -> str:

        model = value.strip().removeprefix("models/")

        if not model:
            raise ValueError(
                "GEMINI_MODEL must not be empty."
            )

        return model

    def get_summary(self) -> dict:

        return {
            "api": {
                "api_key_configured": bool(
                    self.ai_service_api_key
                    and self.ai_service_api_key.get_secret_value().strip()
                ),
                "docs_enabled": self.api_docs_enabled,
                "max_concurrent_generations": (
                    self.api_max_concurrent_generations
                ),
            },
            
            "application": {
                "name": self.app_name,
                "environment": self.app_env,
                "host": self.app_host,
                "port": self.app_port,
            },

            "text_generation": {
                "provider": self.text_provider,
                "model": self.gemini_model,
                "api_key_configured": bool(
                    self.gemini_api_key.get_secret_value()
                ),
                "temperature": self.gemini_temperature,
                "max_output_tokens": (
                    self.gemini_max_output_tokens
                ),
                "timeout_seconds": (
                    self.gemini_timeout_seconds
                ),
                "max_retries": self.gemini_max_retries,
                "retry_delay_seconds": (
                    self.gemini_retry_delay_seconds
                ),
            },

            "image_generation": {
                "provider": self.image_provider or None,
                "model": self.image_model or None,
                "timeout_seconds": self.image_timeout_seconds,
                "generation_steps": self.image_generation_steps,
                "cloudflare_configured": bool(
                    self.cloudflare_account_id
                    and self.cloudflare_account_id.strip()
                    and self.cloudflare_api_token
                    and self.cloudflare_api_token.get_secret_value().strip()
                ),
                "bfl_key_configured": bool(
                    self.bfl_api_key.get_secret_value().strip()
                ),
                "openai_key_configured": bool(
                    self.openai_api_key.get_secret_value().strip()
                ),
            },

            "brand_knowledge": {
                "version": self.brand_knowledge_version,
                "output_language": self.output_language,
            },

            "poster": {
                "width": self.poster_width,
                "height": self.poster_height,
                "format": self.poster_format,
            },
        }


@lru_cache(maxsize=1)
def get_settings() -> Settings:

    try:
        return Settings()

    except ValidationError as error:

        invalid_fields = ", ".join(
            ".".join(str(part) for part in item["loc"])
            for item in error.errors(
                include_input=False,
                include_context=False,
                include_url=False,
            )
        )

        raise ConfigurationError(
            f"Invalid application configuration. "
            f"Check fields: {invalid_fields}"
        ) from None
