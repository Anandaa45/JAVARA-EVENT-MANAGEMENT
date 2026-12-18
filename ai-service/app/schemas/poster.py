from datetime import date
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

ColorTheme = Literal[
    "heritage_beige",
    "forest_harvest",
    "golden_heritage",
    "tropical_culture",
]

class VisualConceptOutput(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    theme: ColorTheme

    visual_concept: str = Field(
        min_length=1,
        max_length=500,
    )

    main_subjects: list[str] = Field(
        min_length=1,
        max_length=5,
    )

ColorThemeOption = Literal[
    "auto",
    "heritage_beige",
    "forest_harvest",
    "golden_heritage",
    "tropical_culture",
]


class PosterRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    event_name: str = Field(
        min_length=1,
        max_length=200,
    )

    description: str = Field(
        min_length=1,
        max_length=3000,
    )

    event_date: date | None = None

    event_time: str | None = Field(
        default=None,
        max_length=100,
    )

    location: str | None = Field(
        default=None,
        max_length=300,
    )

    activities: list[str] = Field(
        default_factory=list,
        max_length=20,
    )

    speakers: list[str] = Field(
        default_factory=list,
        max_length=20,
    )

    price: str | None = Field(
        default=None,
        max_length=100,
    )

    registration_url: str | None = Field(
        default=None,
        max_length=500,
    )

    contact: str | None = Field(
        default=None,
        max_length=200,
    )

    additional_information: str | None = Field(
        default=None,
        max_length=1500,
    )

    theme: ColorThemeOption = "auto"


class VisualPromptOutput(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    theme: ColorTheme

    visual_concept: str = Field(
        min_length=1,
        description="Visual concept in Indonesian.",
    )

    main_subjects: list[str] = Field(
        min_length=1,
        max_length=8,
        description="Main illustration subjects.",
    )

    illustration_prompt: str = Field(
        min_length=1,
        description=(
            "Complete image generation prompt "
            "written in English."
        ),
    )

    negative_prompt: str = Field(
        min_length=1,
        description=(
            "Visual elements that must be avoided."
        ),
    )

    
class PosterGenerationTimings(BaseModel):
    visual_prompt_ms: float = Field(ge=0)
    image_generation_ms: float = Field(ge=0)
    background_removal_ms: float = Field(ge=0)
    composition_ms: float = Field(ge=0)
    total_ms: float = Field(ge=0)


class PosterGenerationResult(BaseModel):
    generation_id: str
    theme: ColorTheme
    poster_path: Path
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    format: Literal["PNG"] = "PNG"

    file_size_bytes: int = Field(gt=0)

    visual_prompt: VisualPromptOutput

    timings: PosterGenerationTimings


class PosterOutput(BaseModel):
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)

    generation_id: str
    theme: ColorTheme
    image_base64: str = Field(
        min_length=1,
        description="Base64-encoded PNG without a data URI prefix.",
        json_schema_extra={"contentEncoding": "base64", "contentMediaType": "image/png"},
    )

    width: int = Field(gt=0)
    height: int = Field(gt=0)

    mime_type: Literal["image/png"] = "image/png"


class PosterResponse(BaseModel):

    model_config = ConfigDict(json_schema_serialization_defaults_required=True)

    success: Literal[True] = True
    data: PosterOutput

