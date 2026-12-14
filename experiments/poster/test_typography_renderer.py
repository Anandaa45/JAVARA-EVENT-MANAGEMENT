from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

from app.core.poster_layout import (
    DEFAULT_POSTER_LAYOUT,
)
from app.services.template_manager import (
    THEME_CONFIGS,
    TemplateManager,
)
from app.services.typography_renderer import (
    TypographyRenderer,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "experiments"
    / "poster"
    / "typography"
)

TEST_TITLES = [
    "Future Table",
    "Future Table: Warisan Pangan Nusantara",
    (
        "Merayakan Keanekaragaman Hayati "
        "dan Warisan Pangan Indonesia"
    ),
]

TEST_DETAILS = (
    "28 DESEMBER 2026\n"
    "18.00 WIB\n"
    "Jakarta, Indonesia"
)


def place_logo(
    canvas: Image.Image,
    logo: Image.Image,
    box: tuple[int, int, int, int],
) -> None:
    x1, y1, x2, y2 = box

    resized = ImageOps.contain(
        logo,
        (x2 - x1, y2 - y1),
        method=Image.Resampling.LANCZOS,
    )

    x = x1 + (x2 - x1 - resized.width) // 2
    y = y1 + (y2 - y1 - resized.height) // 2

    canvas.alpha_composite(
        resized,
        dest=(x, y),
    )


def main() -> None:
    manager = TemplateManager()
    renderer = TypographyRenderer()
    layout = DEFAULT_POSTER_LAYOUT

    manager.validate_assets()

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    logo = manager.load_logo()

    for theme in THEME_CONFIGS:
        config = manager.get_theme_config(theme)

        for index, title in enumerate(
            TEST_TITLES,
            start=1,
        ):
            canvas = manager.load_background(theme)

            place_logo(
                canvas,
                logo,
                layout.logo_box,
            )

            title_result = renderer.render(
                image=canvas,
                text=title,
                font_path=manager.heading_font_path,
                box=layout.title_box,
                color=config.text_color,
                max_font_size=layout.heading_max_size,
                min_font_size=layout.heading_min_size,
                spacing=layout.heading_line_spacing,
            )

            details_result = renderer.render(
                image=canvas,
                text=TEST_DETAILS,
                font_path=manager.body_font_path,
                box=layout.details_box,
                color=config.text_color,
                max_font_size=layout.body_max_size,
                min_font_size=layout.body_min_size,
                spacing=layout.body_line_spacing,
            )

            draw = ImageDraw.Draw(canvas)

            for box in (
                layout.logo_box,
                layout.title_box,
                layout.illustration_box,
                layout.details_box,
            ):
                draw.rectangle(
                    box,
                    outline=config.accent_color,
                    width=2,
                )

            renderer.render(
                image=canvas,
                text="ILLUSTRATION AREA",
                font_path=manager.body_font_path,
                box=layout.illustration_box,
                color=config.text_color,
                max_font_size=28,
                min_font_size=18,
            )

            output_path = (
                OUTPUT_DIR
                / f"{theme}_title_{index}.png"
            )

            canvas.convert("RGB").save(
                output_path,
                format="PNG",
            )

            print("-" * 60)
            print(f"Theme: {theme}")
            print(f"Title: {title}")
            print(f"Title font: {title_result.font_size}")
            print(f"Body font: {details_result.font_size}")
            print(f"Output: {output_path}")

    print("=" * 60)
    print("Typography preview generation completed.")


if __name__ == "__main__":
    main()
