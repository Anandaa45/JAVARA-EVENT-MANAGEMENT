
from dataclasses import dataclass


BoundingBox = tuple[int, int, int, int]


@dataclass(frozen=True)
class PosterLayout:
    """Fixed layout configuration for JAVARA posters."""

    width: int = 1080
    height: int = 1440

    logo_box: BoundingBox = (
        300, 40, 780, 168
    )

    title_box: BoundingBox = (
        72, 190, 1008, 440
    )

    illustration_box: BoundingBox = (
        90, 460, 990, 1120
    )

    details_box: BoundingBox = (
        72, 1150, 1008, 1370
    )

    heading_max_size: int = 100
    heading_min_size: int = 28

    body_max_size: int = 38
    body_min_size: int = 18

    heading_line_spacing: int = 10
    body_line_spacing: int = 12


DEFAULT_POSTER_LAYOUT = PosterLayout()
