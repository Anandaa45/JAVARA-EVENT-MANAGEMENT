import json
from contextlib import nullcontext

from app.clients.gemini_client import GeminiClient
from app.prompts.photography_prompt import (
    PHOTOGRAPHY_SYSTEM_INSTRUCTION,
    PhotographyPromptBuilder,
)
from app.schemas.poster_v2 import CarouselContent, SinglePostContent
from app.schemas.visual_v2 import (
    CarouselPhotographyConcept,
    PhotographyPromptOutput,
    SinglePhotographyConcept,
)
from app.services.context_builder import ContextBuilder


class VisualPromptGeneratorV2:

    def __init__(
        self,
        client: GeminiClient | None = None,
        prompt_builder: PhotographyPromptBuilder | None = None,
        context_builder: ContextBuilder | None = None,
    ) -> None:
        self.client = client
        self.prompt_builder = (
            prompt_builder if prompt_builder is not None else PhotographyPromptBuilder()
        )
        self.context_builder = context_builder if context_builder is not None else ContextBuilder()

    def generate(
        self,
        content: SinglePostContent | CarouselContent,
        event_description: str | None = None,
    ) -> PhotographyPromptOutput:
        visual_context = self.context_builder.build_visual_context(max_references=0)
        # Share the brand profile while keeping V2 photography direction independent.
        brand_profile = json.dumps(
            visual_context.brand_profile, ensure_ascii=False, separators=(",", ":")
        )
        event_prompt = self.prompt_builder.build_concept_prompt(content, event_description)
        prompt = f"BRAND PROFILE:\n{brand_profile}\n\n{event_prompt}"
        response_schema = (
            CarouselPhotographyConcept
            if isinstance(content, CarouselContent)
            else SinglePhotographyConcept
        )

        client_context = nullcontext(self.client) if self.client is not None else GeminiClient()
        with client_context as client:
            result = client.generate_structured(
                prompt=prompt,
                response_schema=response_schema,
                system_instruction=PHOTOGRAPHY_SYSTEM_INSTRUCTION,
            )

        return self.prompt_builder.build_photography_prompts(result.data)
