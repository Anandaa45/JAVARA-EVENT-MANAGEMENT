
from datetime import date
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


CaptionStyle = Literal[
    "cultural_storytelling",
    "curated_experience",
    "informative_announcement",
]

CaptionStyleOption = Literal[
    "auto",
    "cultural_storytelling",
    "curated_experience",
    "informative_announcement",
]


class CaptionRequest(BaseModel):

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

    style: CaptionStyleOption = "auto"

    @field_validator(
        "activities",
        "speakers",
    )
    @classmethod
    def clean_list(
        cls,
        values: list[str],
    ) -> list[str]:

        cleaned = []

        for value in values:

            value = value.strip()

            if len(value) > 300:
                raise ValueError(
                    "List item exceeds 300 characters."
                )

            if value:
                cleaned.append(value)

        return cleaned


class CaptionOutput(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    caption: str = Field(
        min_length=1,
        description=(
            "Complete social media caption "
            "written in Indonesian."
        ),
    )

    style: CaptionStyle = Field(
        description=(
            "Caption style selected for the event."
        ),
    )


class CaptionResponse(BaseModel):

    success: Literal[True] = True

    data: CaptionOutput
