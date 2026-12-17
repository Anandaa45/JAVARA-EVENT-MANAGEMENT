import re

from app.schemas.poster import PosterRequest
from app.schemas.poster_v2 import (
    CarouselContent,
    FeaturedEventContent,
    FeaturedEventType,
    HeroCoverContent,
    SinglePostContent,
    TimelineContent,
    TimelineDay,
    TimelineSession,
)


class EventContentBuildError(ValueError):
    """Raised when the request cannot supply the required poster content."""


# The order also sets the automatic selection priority.
_FEATURED_EVENT_PATTERNS = {
    FeaturedEventType.EXCLUSIVE_DINING: r"\b(?:exclusive dining|jamuan eksklusif)\b",
    FeaturedEventType.MASTERCLASS: r"\bmaster[\s-]*class(?:es)?\b",
    FeaturedEventType.COOKING_DEMO: (
        r"\b(?:cooking (?:demo|demonstration)s?|(?:demo|demonstrasi) masak)\b"
    ),
    FeaturedEventType.WORKSHOP: r"\b(?:workshops?|lokakarya)\b",
    FeaturedEventType.POPUP_MARKET: r"\bpop[\s-]*up markets?\b",
}
_FEATURED_EVENT_PRIORITY = {
    event_type: priority
    for priority, event_type in enumerate(_FEATURED_EVENT_PATTERNS)
}


def _infer_featured_event_type(title: str) -> FeaturedEventType:
    normalized = " ".join(title.casefold().split())
    for event_type, pattern in _FEATURED_EVENT_PATTERNS.items():
        if re.search(pattern, normalized):
            return event_type
    return FeaturedEventType.OTHER


def _match_activity_title(titles: list[str], activity_title: str) -> str:
    title = activity_title.strip()
    if title in titles:
        return title

    normalized = " ".join(title.casefold().split())
    for candidate in titles:
        if " ".join(candidate.casefold().split()) == normalized:
            return candidate
    raise EventContentBuildError(
        "Featured activity must appear in the poster request activities."
    )


class EventContentBuilder:
    """Map the existing poster request to internal Poster V2 content."""

    @staticmethod
    def _activity_titles(request: PosterRequest) -> list[str]:
        return [title for activity in request.activities if (title := activity.strip())]

    def build_hero(self, request: PosterRequest) -> HeroCoverContent:
        return HeroCoverContent(
            main_title=request.event_name,
            event_date=request.event_date.isoformat() if request.event_date else None,
            event_time=request.event_time or None,
            location=request.location or None,
            activities=self._activity_titles(request),
            price=request.price or None,
            contact=request.contact or None,
            registration_url=request.registration_url or None,
        )

    def build_single_post(self, request: PosterRequest) -> SinglePostContent:
        return SinglePostContent(hero=self.build_hero(request))

    def build_timeline(self, request: PosterRequest) -> TimelineContent:
        sessions = [
            TimelineSession(title=title) for title in self._activity_titles(request)
        ]
        if not sessions:
            raise EventContentBuildError("Timeline requires at least one activity.")

        # PosterRequest supplies one event date and an ordered list of activity titles.
        return TimelineContent(
            event_title=request.event_name,
            days=[TimelineDay(date=request.event_date, sessions=sessions)],
            contact=request.contact or None,
            location=request.location or None,
        )

    def build_featured_event(
        self,
        request: PosterRequest,
        *,
        activity_title: str | None = None,
        event_type: FeaturedEventType | None = None,
    ) -> FeaturedEventContent:
        """Select an activity by priority or by its full title."""
        titles = self._activity_titles(request)
        if not titles:
            raise EventContentBuildError("Featured event requires at least one activity.")

        if activity_title is None:
            candidates = ((title, _infer_featured_event_type(title)) for title in titles)
            title, inferred_type = min(
                candidates,
                key=lambda candidate: _FEATURED_EVENT_PRIORITY.get(
                    candidate[1], len(_FEATURED_EVENT_PRIORITY)
                ),
            )
        else:
            title = _match_activity_title(titles, activity_title)
            inferred_type = _infer_featured_event_type(title)

        # Event-wide details in PosterRequest are not scoped to this activity.
        return FeaturedEventContent(title=title, event_type=event_type or inferred_type)

    def build_carousel(
        self,
        request: PosterRequest,
        *,
        activity_title: str | None = None,
        event_type: FeaturedEventType | None = None,
    ) -> CarouselContent:
        return CarouselContent(
            hero=self.build_hero(request),
            timeline=self.build_timeline(request),
            featured_event=self.build_featured_event(
                request,
                activity_title=activity_title,
                event_type=event_type,
            ),
        )
