from app.clients.gemini_client import GeminiClient
from app.core.exceptions import GeminiResponseError

from app.prompts.visual_prompt import (
    VISUAL_SYSTEM_INSTRUCTION,
    VisualPromptBuilder,
)

from app.schemas.poster import (
    PosterRequest,
    VisualPromptOutput,
)


class VisualPromptGenerator:

    def __init__(
        self,
        client: GeminiClient | None = None,
        prompt_builder: VisualPromptBuilder | None = None,
    ):

        self.client = client

        self.prompt_builder = (
            prompt_builder
            if prompt_builder is not None
            else VisualPromptBuilder()
        )

    def generate(
        self,
        request: PosterRequest,
    ) -> VisualPromptOutput:

        prompt = self.prompt_builder.build(request)

        if self.client is not None:

            result = self.client.generate_structured(
                prompt=prompt,
                response_schema=VisualPromptOutput,
                system_instruction=(
                    VISUAL_SYSTEM_INSTRUCTION
                ),
            )

        else:

            with GeminiClient() as client:

                result = client.generate_structured(
                    prompt=prompt,
                    response_schema=VisualPromptOutput,
                    system_instruction=(
                        VISUAL_SYSTEM_INSTRUCTION
                    ),
                )

        output = result.data

        if (
            request.theme != "auto"
            and output.theme != request.theme
        ):

            raise GeminiResponseError(
                "Generated visual theme does not "
                "match the requested theme."
            )

        return output
