from contextlib import ExitStack, closing
from PIL import Image
from app.core.exceptions import GeminiResponseError, ImageResponseError
from app.schemas.poster import PosterRequest
from app.schemas.poster_v2 import CarouselContent, SinglePostContent
from app.schemas.poster_v2_response import CarouselV2Response, SinglePosterV2Response
from app.services.composers.editorial_config import HERO_LOGO_PATH
from app.services.composers.featured_event import FeaturedEventComposer
from app.services.composers.hero_cover import HeroCoverComposer
from app.services.composers.timeline import TimelineComposer
from app.services.event_content_builder import EventContentBuildError, EventContentBuilder
from app.services.photography_background_generator import (
    PhotographyBackgroundGenerator,
    PhotographyBackgrounds,
)
from app.services.poster_v2_response_builder import PosterV2ResponseBuilder
from app.services.visual_prompt_generator_v2 import VisualPromptGeneratorV2

class PosterGeneratorV2:
    def __init__(
        self,
        *,
        visual_prompt_generator: VisualPromptGeneratorV2 | None = None,
        background_generator: PhotographyBackgroundGenerator | None = None,
    ) -> None:
        self.visual_prompt_generator = (
            visual_prompt_generator
            if visual_prompt_generator is not None
            else VisualPromptGeneratorV2()
        )
        self.background_generator = (
            background_generator
            if background_generator is not None
            else PhotographyBackgroundGenerator()
        )
        self.content_builder = EventContentBuilder()
        self.hero_composer = HeroCoverComposer()
        self.timeline_composer = TimelineComposer()
        self.featured_composer = FeaturedEventComposer()
        self.response_builder = PosterV2ResponseBuilder()

    def generate_single(self, request: PosterRequest) -> SinglePosterV2Response:
        content = self.content_builder.build_single_post(request)
        with Image.open(HERO_LOGO_PATH) as logo, ExitStack() as images:
            logo.load()
            backgrounds = self._generate_backgrounds(content, request.description, images)
            hero = images.enter_context(
                closing(self.hero_composer.compose(content.hero, backgrounds.hero, logo, False))
            )
            return self.response_builder.build_single(hero)

    def generate_carousel(
        self, request: PosterRequest, *, activity_title: str | None = None
    ) -> CarouselV2Response:
        content = self.content_builder.build_carousel(request, activity_title=activity_title)
        try:
            self.timeline_composer.calculate_session_height(content.timeline)
        except ValueError as error:
            raise EventContentBuildError(str(error)) from error

        with Image.open(HERO_LOGO_PATH) as logo, ExitStack() as images:
            logo.load()
            backgrounds = self._generate_backgrounds(content, request.description, images)
            if backgrounds.featured is None:
                raise ImageResponseError("Carousel generation did not return a Featured background.")

            hero = images.enter_context(
                closing(self.hero_composer.compose(content.hero, backgrounds.hero, logo, False))
            )
            timeline = images.enter_context(
                closing(self.timeline_composer.compose(content.timeline, backgrounds.hero, logo))
            )
            featured = images.enter_context(
                closing(self.featured_composer.compose(content.featured_event, backgrounds.featured, logo))
            )
            return self.response_builder.build_carousel(hero, timeline, featured)

    def _generate_backgrounds(
        self,
        content: SinglePostContent | CarouselContent,
        event_description: str,
        images: ExitStack,
    ) -> PhotographyBackgrounds:
        prompts = self.visual_prompt_generator.generate(content, event_description)
        if isinstance(content, CarouselContent) != (prompts.featured_prompt is not None):
            raise GeminiResponseError("Photography prompts do not match the requested poster mode.")

        backgrounds = self.background_generator.generate(prompts)
        images.callback(backgrounds.hero.close)
        if backgrounds.featured is not None:
            images.callback(backgrounds.featured.close)
        return backgrounds
