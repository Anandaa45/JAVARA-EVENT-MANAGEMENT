from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

ColorTheme = Literal[
    "heritage_beige",
    "forest_harvest",
    "golden_heritage",
    "tropical_culture",
]

class VisualConceptOutput(BaseModel):
    """AI-generated visual concept."""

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
