from typing import Literal
from typing_extensions import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


CAROUSEL_SLIDE_ORDER = (
    (1, "hero_cover"),
    (2, "timeline"),
    (3, "featured_event"),
)


class PosterV2ResponseBase(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_serialization_defaults_required=True)


class PosterV2ImageData(PosterV2ResponseBase):
    image_base64: str = Field(
        min_length=1,
        description="Base64-encoded PNG without a data URI prefix.",
        json_schema_extra={"contentEncoding": "base64", "contentMediaType": "image/png"},
    )
    width: Literal[1080] = 1080
    height: Literal[1350] = 1350
    mime_type: Literal["image/png"] = "image/png"


class SinglePosterV2Data(PosterV2ImageData):
    generation_id: str = Field(min_length=1)
    theme: Literal["dark_editorial"] = "dark_editorial"


class CarouselSlide(PosterV2ImageData):
    slide_number: Literal[1, 2, 3]
    type: Literal["hero_cover", "timeline", "featured_event"]


class CarouselV2Data(PosterV2ResponseBase):
    generation_id: str = Field(min_length=1)
    theme: Literal["dark_editorial"] = "dark_editorial"
    total_slides: Literal[3] = 3
    slides: list[CarouselSlide] = Field(
        min_length=3,
        max_length=3,
        description="Slides in order: 1 hero_cover, 2 timeline, and 3 featured_event.",
    )

    @model_validator(mode="after")
    def validate_slide_order(self) -> Self:
        actual = tuple((slide.slide_number, slide.type) for slide in self.slides)
        if actual != CAROUSEL_SLIDE_ORDER:
            raise ValueError(
                "Carousel must contain Hero Cover, Timeline and Featured Event in the correct order."
            )
        return self


class SinglePosterV2Response(PosterV2ResponseBase):
    success: Literal[True] = True
    data: SinglePosterV2Data


class CarouselV2Response(PosterV2ResponseBase):
    success: Literal[True] = True
    data: CarouselV2Data
