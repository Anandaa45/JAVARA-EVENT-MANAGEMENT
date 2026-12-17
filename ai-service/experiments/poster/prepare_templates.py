
from pathlib import Path

from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parents[2]

TEMPLATE_DIR = PROJECT_ROOT / "assets" / "templates"

POSTER_WIDTH = 1080
POSTER_HEIGHT = 1440

THEME_BACKGROUNDS = {
    "heritage_beige": "#D8CBB4",
    "forest_harvest": "#C5B77A",
    "golden_heritage": "#C39338",
    "tropical_culture": "#D8B78E",
}


def prepare_templates() -> None:
    """Generate reusable poster background templates."""

    TEMPLATE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("=" * 60)
    print("JAVARA POSTER TEMPLATE PREPARATION")
    print("=" * 60)

    for theme, background_color in THEME_BACKGROUNDS.items():

        output_path = TEMPLATE_DIR / f"{theme}.png"

        if output_path.exists():
            print(f"Skipped existing template: {theme}")
            continue

        image = Image.new(
            mode="RGB",
            size=(POSTER_WIDTH, POSTER_HEIGHT),
            color=background_color,
        )

        image.save(
            output_path,
            format="PNG",
        )

        print(f"Theme: {theme}")
        print(f"Color: {background_color}")
        print(f"Size: {image.size}")
        print(f"Output: {output_path}")
        print("-" * 60)

    print("Template preparation completed.")


if __name__ == "__main__":
    prepare_templates()
