from datetime import date

import pytest

from app.schemas.poster import PosterRequest
from app.schemas.poster_v2 import FeaturedEventType
from app.services.event_content_builder import EventContentBuildError, EventContentBuilder


@pytest.fixture
def poster_request() -> PosterRequest:
    return PosterRequest(
        event_name=" Jamuan Puan Rimba ",
        description="Rangkaian kegiatan pangan Nusantara.",
        event_date=date(2026, 12, 20),
        event_time="10.00–20.00 WIB",
        location="Javara Culture Jakarta",
        activities=[" Pop-up Market ", " ", "Masterclass"],
        speakers=["Narasumber acara"],
        price="Rp350.000/pax",
        contact="Tim JAVARA",
        registration_url="https://example.com/daftar",
        additional_information="Informasi umum untuk peserta.",
    )


def test_build_single_post_maps_hero_fields(poster_request):
    content = EventContentBuilder().build_single_post(poster_request)

    assert content.hero.model_dump() == {
        "main_title": "Jamuan Puan Rimba",
        "subtitle": None,
        "kicker": None,
        "tagline": None,
        "event_date": "2026-12-20",
        "event_time": "10.00–20.00 WIB",
        "location": "Javara Culture Jakarta",
        "activities": ["Pop-up Market", "Masterclass"],
        "price": "Rp350.000/pax",
        "contact": "Tim JAVARA",
        "registration_url": "https://example.com/daftar",
    }


def test_single_post_accepts_blank_optional_fields_and_no_activities():
    request = PosterRequest(
        event_name="Test Event",
        description="Deskripsi acara.",
        event_time=" ",
        location=" ",
        price=" ",
        contact=" ",
        registration_url=" ",
    )

    hero = EventContentBuilder().build_single_post(request).hero

    assert hero.model_dump(exclude_none=True) == {
        "main_title": "Test Event",
        "activities": [],
    }


def test_timeline_preserves_activity_order_without_inventing_schedule(poster_request):
    timeline = EventContentBuilder().build_timeline(poster_request)

    assert timeline.event_title == poster_request.event_name
    assert timeline.contact == poster_request.contact
    assert timeline.location == poster_request.location
    assert len(timeline.days) == 1
    assert timeline.days[0].date == date(2026, 12, 20)
    assert [
        session.model_dump(exclude_none=True) for session in timeline.days[0].sessions
    ] == [{"title": "Pop-up Market"}, {"title": "Masterclass"}]


def test_timeline_accepts_missing_event_date():
    request = PosterRequest(
        event_name="Test Event",
        description="Deskripsi acara.",
        activities=["Cooking Demo"],
    )

    timeline = EventContentBuilder().build_timeline(request)

    assert timeline.days[0].date is None
    assert timeline.days[0].sessions[0].title == "Cooking Demo"


@pytest.mark.parametrize("activities", [[], [" ", "\t"]])
def test_timeline_requires_an_activity(activities):
    request = PosterRequest(
        event_name="Test Event",
        description="Deskripsi acara.",
        activities=activities,
    )

    with pytest.raises(EventContentBuildError, match="at least one activity"):
        EventContentBuilder().build_timeline(request)


def test_featured_event_uses_only_activity_content(poster_request):
    featured = EventContentBuilder().build_featured_event(
        poster_request,
        activity_title=" Pop-up Market ",
    )

    assert featured.model_dump(mode="json", exclude_none=True) == {
        "title": "Pop-up Market",
        "event_type": "popup_market",
        "speakers": [],
    }


def test_carousel_rejects_an_activity_missing_from_the_request(poster_request):
    with pytest.raises(EventContentBuildError, match="must appear"):
        EventContentBuilder().build_carousel(
            poster_request,
            activity_title="Exclusive Dining",
        )


def test_build_carousel_uses_the_supplied_featured_activity(poster_request):
    original_request = poster_request.model_dump()
    carousel = EventContentBuilder().build_carousel(
        poster_request,
        activity_title="Masterclass",
        event_type=FeaturedEventType.MASTERCLASS,
    )

    assert carousel.hero.activities == ["Pop-up Market", "Masterclass"]
    assert carousel.timeline.days[0].sessions[1].title == "Masterclass"
    assert carousel.featured_event.title == "Masterclass"
    assert carousel.featured_event.event_type is FeaturedEventType.MASTERCLASS
    assert poster_request.model_dump() == original_request


def test_build_carousel_selects_featured_activity_automatically(poster_request):
    carousel = EventContentBuilder().build_carousel(poster_request)

    assert carousel.featured_event.title == "Masterclass"
    assert carousel.featured_event.event_type is FeaturedEventType.MASTERCLASS


def test_automatic_selection_uses_category_priority_and_request_order():
    request = PosterRequest(
        event_name="Test Event",
        description="Deskripsi acara.",
        activities=[
            "Pop-up Market",
            "Demo Masak",
            "Flavor Masterclass",
            "Jamuan Eksklusif Puan Rimba",
            "Exclusive Dining",
        ],
    )

    featured = EventContentBuilder().build_featured_event(request)

    assert featured.title == "Jamuan Eksklusif Puan Rimba"
    assert featured.event_type is FeaturedEventType.EXCLUSIVE_DINING


def test_automatic_selection_falls_back_to_first_available_activity():
    request = PosterRequest(
        event_name="Exclusive Dining",
        description="Termasuk masterclass.",
        activities=[" ", "Pameran Pangan", "Tur Kebun"],
    )

    featured = EventContentBuilder().build_featured_event(request)

    assert featured.title == "Pameran Pangan"
    assert featured.event_type is FeaturedEventType.OTHER


def test_manual_selection_overrides_priority_and_keeps_original_title(poster_request):
    featured = EventContentBuilder().build_featured_event(
        poster_request,
        activity_title="  POP-UP   MARKET  ",
    )

    assert featured.title == "Pop-up Market"
    assert featured.event_type is FeaturedEventType.POPUP_MARKET


@pytest.mark.parametrize(
    ("title", "expected_type"),
    [
        ("COOKING DEMONSTRATION: Rempah Lokal", FeaturedEventType.COOKING_DEMO),
        ("Demo Masak: Sambal", FeaturedEventType.COOKING_DEMO),
        ("Lokakarya Fermentasi", FeaturedEventType.WORKSHOP),
        ("Flavour Master Class", FeaturedEventType.MASTERCLASS),
        ("Superworkshop", FeaturedEventType.OTHER),
    ],
)
def test_featured_event_infers_category_from_activity_title(title, expected_type):
    request = PosterRequest(
        event_name="Test Event",
        description="Deskripsi acara.",
        activities=[title],
    )

    featured = EventContentBuilder().build_featured_event(request)

    assert featured.event_type is expected_type


@pytest.mark.parametrize("title", ["", " ", "Master"])
def test_manual_selection_rejects_blank_or_partial_titles(poster_request, title):
    with pytest.raises(EventContentBuildError, match="must appear"):
        EventContentBuilder().build_featured_event(poster_request, activity_title=title)


def test_automatic_selection_requires_at_least_one_available_activity():
    request = PosterRequest(
        event_name="Test Event",
        description="Deskripsi acara.",
        activities=[" "],
    )

    with pytest.raises(EventContentBuildError, match="at least one activity"):
        EventContentBuilder().build_featured_event(request)

@pytest.mark.parametrize(
    ("earlier_activity", "preferred_activity", "expected_type"),
    [
        ("Tur Kebun", "Pop-up Market", FeaturedEventType.POPUP_MARKET),
        ("Pop-up Market", "Lokakarya Fermentasi", FeaturedEventType.WORKSHOP),
        ("Lokakarya Fermentasi", "Demo Masak", FeaturedEventType.COOKING_DEMO),
    ],
)
def test_automatic_selection_ranks_lower_priority_categories(
    earlier_activity, preferred_activity, expected_type
):
    request = PosterRequest(
        event_name="Test Event",
        description="Deskripsi acara.",
        activities=[earlier_activity, preferred_activity],
    )

    featured = EventContentBuilder().build_featured_event(request)

    assert featured.title == preferred_activity
    assert featured.event_type is expected_type


@pytest.mark.parametrize(
    ("requested_title", "expected_title"),
    [
        ("WORKSHOP COKELAT", "WORKSHOP COKELAT"),
        ("workshop cokelat", "Workshop Cokelat"),
    ],
)
def test_manual_title_collision_prefers_exact_then_first_normalized_match(
    requested_title, expected_title
):
    request = PosterRequest(
        event_name="Test Event",
        description="Deskripsi acara.",
        activities=["Workshop Cokelat", "WORKSHOP COKELAT"],
    )

    featured = EventContentBuilder().build_featured_event(
        request,
        activity_title=requested_title,
    )

    assert featured.title == expected_title
    assert featured.event_type is FeaturedEventType.WORKSHOP


def test_explicit_featured_type_overrides_inferred_type(poster_request):
    carousel = EventContentBuilder().build_carousel(
        poster_request,
        activity_title="Masterclass",
        event_type=FeaturedEventType.OTHER,
    )

    assert carousel.featured_event.title == "Masterclass"
    assert carousel.featured_event.event_type is FeaturedEventType.OTHER


def test_carousel_activity_lists_are_independent_of_each_other_and_the_request(
    poster_request,
):
    builder = EventContentBuilder()
    original_activities = poster_request.activities.copy()
    carousel = builder.build_carousel(poster_request)
    carousel.hero.activities.clear()
    carousel.timeline.days[0].sessions.clear()

    rebuilt = builder.build_carousel(poster_request)
    assert rebuilt.hero.activities == ["Pop-up Market", "Masterclass"]
    assert [session.title for session in rebuilt.timeline.days[0].sessions] == [
        "Pop-up Market",
        "Masterclass",
    ]
    assert poster_request.activities == original_activities
