from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]

FONT_DIR = ROOT_DIR / "assets" / "fonts" / "editorial"
HERO_LOGO_PATH = ROOT_DIR / "assets" / "logos" / "new_javara_logo.png"

POSTER_WIDTH = 1080
POSTER_HEIGHT = 1350

POSTER_SIZE = (
    POSTER_WIDTH,
    POSTER_HEIGHT,
)

COLORS = {
    "background": "#0C0806",
    "heading": "#FFF9EE",
    "gold": "#E4C181",
    "frame": "#E2BE7F",
    "subtitle": "#F5E9D4",
    "overlay": "#0A0705",
    "shadow": "#100A06",
    "body": "#F7F2E8",
}

FONTS = {
    "heading": "cinzel_medium.ttf",
    "heading_semibold": "cinzel_semibold.ttf",

    "editorial": "cormorant_medium.ttf",
    "editorial_semibold": "cormorant_semibold.ttf",
    "editorial_bold": "cormorant_bold.ttf",
    "editorial_italic": "cormorant_medium_italic.ttf",

    "body": "plus_jakarta_regular.ttf",
    "body_medium": "plus_jakarta_medium.ttf",
    "body_semibold": "plus_jakarta_semibold.ttf",
    "body_bold": "plus_jakarta_bold.ttf",
}

HERO_LAYOUT = {
    "logo": (405, 63, 675, 143),
    "title": (72, 130, 1008, 380),
    "subtitle": (72, 390, 1008, 460),
    "kicker": (72, 470, 1008, 496),
    "tagline": (72, 498, 1008, 545),
    "activities": (72, 875, 1008, 975),
    "details": (72, 1025, 535, 1260),
    "reservation": (570, 1025, 1008, 1260),
}

HERO_FONT_SIZES = {
    "title": 102,
    "subtitle": 52,
    "kicker": 19,
    "tagline": 31,
    "activities": 37,
    "details": 19,
    "reservation": 19,
}

FRAME_MARGIN = 24
FRAME_WIDTH = 1

CONTENT_PADDING = 72
LOGO_RULE_WIDTH = 160
LOGO_RULE_GAP = 2
ACTIVITIES_FOOTER_GAP = 16
FOOTER_RULE = (CONTENT_PADDING, 1000, POSTER_WIDTH - CONTENT_PADDING, 1000)
FOOTER_BOTTOM = POSTER_HEIGHT - FRAME_MARGIN - 46

TIMELINE_LAYOUT = {
    "logo": (440, 38, 640, 98),
    "heading": (72, 135, 1008, 235),
    "event_title": (72, 245, 1008, 315),
    "content": (72, 345, 1008, 1110),
    "location": (72, 1150, 535, 1280),
    "reservation": (570, 1150, 1008, 1280),
}

TIMELINE_FONT_SIZES = {
    "heading": 66,
    "event_title": 28,
    "day_name": 16,
    "day_number": 72,
    "month": 22,
    "session_time": 15,
    "session_title": 33,
    "session_description": 16,
    "footer": 19,
}

TIMELINE_DATE_COLUMN_WIDTH = 220
TIMELINE_DAY_GAP = 18
TIMELINE_MIN_SESSION_HEIGHT = 92
TIMELINE_MAX_SESSION_HEIGHT = 160
TIMELINE_BACKGROUND_DARKNESS = 0.76

FEATURED_LAYOUT = {
    "logo": HERO_LAYOUT["logo"],
    "category": (72, 155, 1008, 185),
    "title": (72, 192, 1008, 350),
    "subtitle": (72, 360, 1008, 425),
    "speakers": (72, 435, 1008, 490),
    "portrait": (100, 490, 980, 1010),
    "description": (100, 870, 980, 1010),
    "details": (72, 1050, 535, 1270),
    "price": (570, 1050, 1008, 1150),
    "reservation": (570, 1160, 1008, 1270),
}

FEATURED_FOOTER_BOTTOM = POSTER_HEIGHT - FRAME_MARGIN - 46
FEATURED_DESCRIPTION_GAP = 16

FEATURED_FONT_SIZES = {
    "category": 20,
    "title": 86,
    "subtitle": 46,
    "speakers": 20,
    "description": 25,
    "details": 24,
    "price": 48,
    "reservation": 19,
}
