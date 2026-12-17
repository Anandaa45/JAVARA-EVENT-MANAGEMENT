from app.clients.gemini_client import GeminiClient
from app.core.exceptions import GeminiResponseError
from app.prompts.caption_prompt import (
    CAPTION_SYSTEM_INSTRUCTION,
    CaptionPromptBuilder,
)

from app.schemas.caption import (
    CaptionRequest,
    CaptionOutput,
    CaptionResponse,
)


class CaptionGenerator:

    def __init__(
        self,
        client: GeminiClient | None = None,
        prompt_builder: CaptionPromptBuilder | None = None,
    ):

        self.client = client

        self.prompt_builder = (
            prompt_builder
            if prompt_builder is not None
            else CaptionPromptBuilder()
        )

    def generate(
        self,
        request: CaptionRequest,
    ) -> CaptionResponse:

        prompt = self.prompt_builder.build(
            request
        )

        if self.client is not None:

            result = self.client.generate_structured(
                prompt=prompt,
                response_schema=CaptionOutput,
                system_instruction=(
                    CAPTION_SYSTEM_INSTRUCTION
                ),
            )

        else:

            with GeminiClient() as client:

                result = client.generate_structured(
                    prompt=prompt,
                    response_schema=CaptionOutput,
                    system_instruction=(
                        CAPTION_SYSTEM_INSTRUCTION
                    ),
                )

        output = result.data

        if (
            request.style != "auto"
            and output.style != request.style
        ):

            raise GeminiResponseError(
                "Generated caption style does not "
                "match the requested style."
            )

        return CaptionResponse(
            data=output,
        )
