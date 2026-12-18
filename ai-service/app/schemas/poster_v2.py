from datetime import date as CalendarDate
from enum import Enum
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)

from app.schemas.poster import PosterRequest


NonEmptyString = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
    ),
]



class PosterMode(str, Enum):
    SINGLE_POST = "single_post"
    CAROUSEL = "carousel"


class FeaturedEventType(str, Enum):
    EXCLUSIVE_DINING = "exclusive_dining"
    MASTERCLASS = "masterclass"
    COOKING_DEMO = "cooking_demo"
    WORKSHOP = "workshop"
    POPUP_MARKET = "popup_market"
    OTHER = "other"


class PosterContentBase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class HeroCoverContent(PosterContentBase):
    main_title: NonEmptyString

    subtitle: NonEmptyString | None = None

    kicker: NonEmptyString | None = None

    tagline: NonEmptyString | None = None

    event_date: NonEmptyString | None = None

    event_time: NonEmptyString | None = None

    location: NonEmptyString | None = None

    activities: list[NonEmptyString] = Field(default_factory=list)

    price: NonEmptyString | None = None

    contact: NonEmptyString | None = None

    registration_url: NonEmptyString | None = None


class TimelineSession(PosterContentBase):
    title: NonEmptyString

    time: NonEmptyString | None = None

    description: NonEmptyString | None = None


class TimelineDay(PosterContentBase):
    date: CalendarDate | None = None

    sessions: list[TimelineSession] = Field(min_length=1)


class TimelineDetails(PosterContentBase):
    days: list[TimelineDay] = Field(min_length=1)
    contact: NonEmptyString | None = None
    location: NonEmptyString | None = None


class TimelineContent(TimelineDetails):
    event_title: NonEmptyString


class FeaturedEventDetails(PosterContentBase):
    event_type: FeaturedEventType | None = None
    title: NonEmptyString | None = None

    subtitle: NonEmptyString | None = None

    description: NonEmptyString | None = None

    speakers: list[NonEmptyString] = Field(default_factory=list)

    event_date: NonEmptyString | None = None

    event_time: NonEmptyString | None = None

    location: NonEmptyString | None = None

    price: NonEmptyString | None = None

    contact: NonEmptyString | None = None

    additional_information: NonEmptyString | None = None


class FeaturedEventContent(FeaturedEventDetails):
    title: NonEmptyString
    event_type: FeaturedEventType = FeaturedEventType.OTHER


class CarouselRequest(PosterRequest):
    activity_title: NonEmptyString | None = Field(
        default=None,
        description=(
            "Title from activities or a timeline session. Omit for automatic selection "
            "or supply the title in featured_event."
        ),
    )
    timeline: TimelineDetails | None = Field(
        default=None,
        description=(
            "Ordered days and sessions. Omit to build a one-day schedule from activities. "
            "Timeline contact and location default to the event-level values."
        ),
    )
    featured_event: FeaturedEventDetails | None = Field(
        default=None,
        description=(
            "Activity-specific details for the Featured Event slide. "
            "If both title and activity_title are supplied, they must identify the same activity."
        ),
    )


class SinglePostContent(PosterContentBase):
    hero: HeroCoverContent


class CarouselContent(PosterContentBase):
    hero: HeroCoverContent

    timeline: TimelineContent

    featured_event: FeaturedEventContent
