
from app.clients.gemini_client import GeminiClient
from app.core.exceptions import GeminiResponseError
from app.prompts.visual_prompt import (
    VISUAL_SYSTEM_INSTRUCTION,
    VisualPromptBuilder,
    build_illustration_prompt,
    build_negative_prompt,
)
from app.schemas.poster import (
    PosterRequest,
    VisualConceptOutput,
    VisualPromptOutput,
)


class VisualPromptGenerator:
    """Generate structured visual prompts for FLUX."""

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
                response_schema=VisualConceptOutput,
                system_instruction=VISUAL_SYSTEM_INSTRUCTION,
            )

        else:
            with GeminiClient() as client:
                result = client.generate_structured(
                    prompt=prompt,
                    response_schema=VisualConceptOutput,
                    system_instruction=VISUAL_SYSTEM_INSTRUCTION,
                )

        concept = result.data

        if (
            request.theme != "auto"
            and concept.theme != request.theme
        ):
            raise GeminiResponseError(
                "Generated theme does not match "
                "the requested theme."
            )

        illustration_prompt = build_illustration_prompt(
            main_subjects=concept.main_subjects,
            theme=concept.theme,
        )

        negative_prompt = build_negative_prompt()

        return VisualPromptOutput(
            theme=concept.theme,
            visual_concept=concept.visual_concept,
            main_subjects=concept.main_subjects,
            illustration_prompt=illustration_prompt,
            negative_prompt=negative_prompt,
        )
