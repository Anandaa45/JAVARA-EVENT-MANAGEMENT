import base64
import binascii
from io import BytesIO
from pathlib import Path
from typing import Literal

import httpx
from PIL import Image, UnidentifiedImageError

from app.core.config import get_settings
from app.core.exceptions import (
    ConfigurationError,
    ImageAuthenticationError,
    ImageGenerationError,
    ImageRateLimitError,
    ImageRequestError,
    ImageResponseError,
    ImageTimeoutError,
    ImageUnavailableError,
)


class ImageGenerationClient:
    """Generate images using Cloudflare Workers AI."""

    BASE_URL = "https://api.cloudflare.com/client/v4"
    MAX_PROMPT_LENGTH = 2048

    def __init__(self):
        self.settings = get_settings()
        self.model = self.settings.image_model
        self.provider = self.settings.image_provider

        if self.provider != "cloudflare":
            raise ConfigurationError(
                "IMAGE_PROVIDER must be cloudflare."
            )

        if not self.model:
            raise ConfigurationError(
                "IMAGE_MODEL is not configured."
            )

        if not self.settings.cloudflare_account_id:
            raise ConfigurationError(
                "CLOUDFLARE_ACCOUNT_ID is not configured."
            )

        if not self.settings.cloudflare_api_token:
            raise ConfigurationError(
                "CLOUDFLARE_API_TOKEN is not configured."
            )

        account_id = self.settings.cloudflare_account_id

        api_token = (
            self.settings.cloudflare_api_token
            .get_secret_value()
        )

        if not api_token.strip():
            raise ConfigurationError(
                "CLOUDFLARE_API_TOKEN cannot be empty."
            )

        self.url = (
            f"{self.BASE_URL}/accounts/"
            f"{account_id}/ai/run/{self.model}"
        )

        self.client = httpx.Client(
            headers={
                "Authorization": f"Bearer {api_token}",
                "Content-Type": "application/json",
            },
            timeout=self.settings.image_timeout_seconds,
        )

    def _build_prompt(
        self,
        prompt: str,
        negative_prompt: str | None = None,
        *,
        style: Literal["illustration", "photography"] = "illustration",
    ) -> str:
        """Build a provider-compatible image prompt."""

        if not prompt.strip():
            raise ValueError(
                "Image prompt cannot be empty."
            )

        parts = [prompt.strip()]

        if negative_prompt and negative_prompt.strip():
            parts.append(
                "Avoid the following elements: "
                + negative_prompt.strip()
            )

        if style == "photography":
            parts.append(
                "Generate a full-bleed editorial photograph. "
                "No text, typography, logos, or watermarks."
            )
        else:
            parts.append(
                "Generate only the illustration. "
                "Use a pure white background. "
                "No text, typography, logos, or watermarks."
            )

        full_prompt = "\n\n".join(parts)

        if len(full_prompt) > self.MAX_PROMPT_LENGTH:
            raise ImageRequestError(
                "Image prompt exceeds the maximum "
                f"length of {self.MAX_PROMPT_LENGTH} "
                "characters."
            )

        return full_prompt

    def _handle_http_error(
        self,
        response: httpx.Response,
    ) -> None:
        """Map provider HTTP errors to application errors."""

        status = response.status_code

        if status in (401, 403):
            raise ImageAuthenticationError(
                "Cloudflare authentication or "
                "authorization failed."
            )

        if status == 429:
            raise ImageRateLimitError(
                "Cloudflare image generation rate "
                "limit or quota exceeded."
            )

        if status in (408, 504):
            raise ImageTimeoutError(
                "Cloudflare image generation timed out."
            )

        if status in (400, 404, 422):
            raise ImageRequestError(
                f"Cloudflare rejected the request: "
                f"HTTP {status}."
            )

        if status >= 500:
            raise ImageUnavailableError(
                f"Cloudflare service unavailable: "
                f"HTTP {status}."
            )

        raise ImageGenerationError(
            f"Cloudflare request failed: HTTP {status}."
        )

    def _extract_image(
        self,
        response: httpx.Response,
    ) -> bytes:
        """Extract and decode the generated image."""

        try:
            data = response.json()
        except ValueError:
            raise ImageResponseError(
                "Cloudflare returned invalid JSON."
            ) from None

        if not isinstance(data, dict):
            raise ImageResponseError(
                "Unexpected Cloudflare response format."
            )

        if not data.get("success"):
            errors = data.get("errors") or []

            error_codes = {
                error.get("code")
                for error in errors
                if isinstance(error, dict)
            }

            if 3036 in error_codes:
                raise ImageRateLimitError(
                    "Cloudflare daily free quota exceeded."
                )

            if 3040 in error_codes:
                raise ImageUnavailableError(
                    "Cloudflare model capacity unavailable."
                )

            raise ImageResponseError(
                "Cloudflare image generation failed."
            )

        result = data.get("result")

        if not isinstance(result, dict):
            raise ImageResponseError(
                "Cloudflare response contains no result."
            )

        encoded_image = result.get("image")

        if not isinstance(encoded_image, str):
            raise ImageResponseError(
                "Cloudflare response contains no image."
            )

        try:
            image_bytes = base64.b64decode(
                encoded_image,
                validate=True,
            )
        except (ValueError, binascii.Error):
            raise ImageResponseError(
                "Cloudflare returned invalid Base64 data."
            ) from None

        if not image_bytes:
            raise ImageResponseError(
                "Generated image data is empty."
            )

        return image_bytes

    def generate(
        self,
        prompt: str,
        output_path: str | Path,
        negative_prompt: str | None = None,
        *,
        style: Literal["illustration", "photography"] = "illustration",
    ) -> Path:
        """Generate an image and save it as PNG."""

        full_prompt = self._build_prompt(
            prompt=prompt,
            negative_prompt=negative_prompt,
            style=style,
        )

        payload = {
            "prompt": full_prompt,
            "steps": self.settings.image_generation_steps,
        }

        try:
            response = self.client.post(
                self.url,
                json=payload,
            )
        except httpx.TimeoutException:
            raise ImageTimeoutError(
                "Cloudflare image generation timed out."
            ) from None
        except httpx.RequestError:
            raise ImageUnavailableError(
                "Unable to connect to Cloudflare."
            ) from None

        if not response.is_success:
            self._handle_http_error(response)

        image_bytes = self._extract_image(response)

        output_path = Path(output_path)

        try:
            with Image.open(BytesIO(image_bytes)) as image:
                image.load()

                output_path.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                image.save(
                    output_path,
                    format="PNG",
                )

        except UnidentifiedImageError:
            raise ImageResponseError(
                "Generated data is not a valid image."
            ) from None
        except OSError:
            raise ImageGenerationError(
                "Unable to decode or save generated image."
            ) from None

        return output_path

    def close(self) -> None:
        """Close the underlying HTTP client."""

        self.client.close()

    def __enter__(self):
        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):
        self.close()
