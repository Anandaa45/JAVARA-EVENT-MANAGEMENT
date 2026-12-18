import pytest

from pydantic import ValidationError

from app.schemas.poster_v2 import (
    CarouselContent,
    FeaturedEventContent,
    FeaturedEventType,
    HeroCoverContent,
    PosterMode,
    SinglePostContent,
    TimelineContent,
    TimelineDay,
    TimelineSession,
)


def test_poster_modes():

    assert PosterMode.SINGLE_POST.value == "single_post"

    assert PosterMode.CAROUSEL.value == "carousel"


def test_minimal_hero_content():

    content = HeroCoverContent(
        main_title="Jamuan Puan Rimba"
    )

    assert content.main_title == "Jamuan Puan Rimba"

    assert content.subtitle is None

    assert content.activities == []


def test_empty_hero_title():

    with pytest.raises(ValidationError):

        HeroCoverContent(
            main_title="   "
        )


def test_single_post_content():

    content = SinglePostContent(
        hero=HeroCoverContent(
            main_title="Farmers' Table"
        )
    )

    assert content.hero.main_title == "Farmers' Table"


def test_timeline_session():

    session = TimelineSession(
        title="Cooking Demo",
        time="14.00 WIB",
    )

    assert session.title == "Cooking Demo"

    assert session.time == "14.00 WIB"


def test_empty_timeline_sessions():

    with pytest.raises(ValidationError):

        TimelineDay(
            sessions=[]
        )


def test_empty_timeline_days():

    with pytest.raises(ValidationError):

        TimelineContent(
            event_title="Test Event",
            days=[],
        )


def test_featured_event_type():

    featured = FeaturedEventContent(
        event_type=FeaturedEventType.MASTERCLASS,
        title="Flavor Masterclass",
    )

    assert featured.event_type == "masterclass"


def test_invalid_featured_event_type():

    with pytest.raises(ValidationError):

        FeaturedEventContent(
            event_type="invalid_type",
            title="Test Event",
        )


def test_carousel_requires_three_components():

    with pytest.raises(ValidationError):

        CarouselContent(
            hero=HeroCoverContent(
                main_title="Test Event"
            )
        )


def test_valid_carousel_content():

    carousel = CarouselContent(
        hero=HeroCoverContent(
            main_title="Test Event"
        ),

        timeline=TimelineContent(
            event_title="Test Event",
            days=[
                TimelineDay(
                    sessions=[
                        TimelineSession(
                            title="Masterclass",
                            time="10.00 WIB",
                        )
                    ]
                )
            ],
        ),

        featured_event=FeaturedEventContent(
            event_type=FeaturedEventType.MASTERCLASS,
            title="Masterclass",
        ),

    )

    assert carousel.hero.main_title == "Test Event"

    assert len(carousel.timeline.days) == 1

    assert carousel.featured_event.title == "Masterclass"

@pytest.mark.parametrize(
    ("schema", "payload", "location"),
    [
        (
            HeroCoverContent,
            {"main_title": "Test Event", "subtitle": " "},
            ("subtitle",),
        ),
        (
            HeroCoverContent,
            {"main_title": "Test Event", "activities": ["Tur Kebun", " "]},
            ("activities", 1),
        ),
        (
            FeaturedEventContent,
            {"title": "Test Event", "speakers": [" "]},
            ("speakers", 0),
        ),
    ],
)
def test_content_rejects_blank_optional_text_and_list_items(schema, payload, location):
    with pytest.raises(ValidationError) as error:
        schema.model_validate(payload)

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [
        (location, "string_too_short")
    ]


def test_carousel_rejects_extra_fields_in_nested_sessions():
    payload = {
        "hero": {"main_title": "Test Event"},
        "timeline": {
            "event_title": "Test Event",
            "days": [{"sessions": [{"title": "Tur Kebun", "speaker": "Nama"}]}],
        },
        "featured_event": {"title": "Tur Kebun"},
    }

    with pytest.raises(ValidationError) as error:
        CarouselContent.model_validate(payload)

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [
        (("timeline", "days", 0, "sessions", 0, "speaker"), "extra_forbidden")
    ]


def test_timeline_rejects_invalid_calendar_date():
    with pytest.raises(ValidationError) as error:
        TimelineDay.model_validate(
            {"date": "2026-02-29", "sessions": [{"title": "Tur Kebun"}]}
        )

    assert [item["loc"] for item in error.value.errors()] == [("date",)]


def test_timeline_json_round_trip_preserves_multiple_days_and_their_sessions():
    timeline = TimelineContent.model_validate(
        {
            "event_title": "Test Event",
            "days": [
                {"date": "2028-02-29", "sessions": [{"title": "Tur Kebun"}]},
                {"date": "2028-03-01", "sessions": [{"title": "Demo Masak"}]},
            ],
        }
    )

    restored = TimelineContent.model_validate_json(timeline.model_dump_json())

    assert restored == timeline
    assert [
        (day.date.isoformat(), [session.title for session in day.sessions])
        for day in restored.days
    ] == [("2028-02-29", ["Tur Kebun"]), ("2028-03-01", ["Demo Masak"])]
