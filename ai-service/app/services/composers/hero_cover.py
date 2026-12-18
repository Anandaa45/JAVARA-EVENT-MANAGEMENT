from contextlib import ExitStack
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw

from app.schemas.poster_v2 import HeroCoverContent
from app.services.composers.editorial_config import (
    ACTIVITIES_FOOTER_GAP,
    COLORS,
    FOOTER_BOTTOM,
    FOOTER_RULE,
    HERO_FONT_SIZES,
    HERO_LAYOUT,
    HERO_LOGO_PATH,
    LOGO_RULE_GAP,
    LOGO_RULE_WIDTH,
)
from app.services.composers.editorial_renderer import EditorialRenderer


class HeroCoverComposer:
    def __init__(self, renderer: EditorialRenderer | None = None) -> None:
        self.renderer = renderer if renderer is not None else EditorialRenderer()

    def compose(
        self,
        content: HeroCoverContent,
        background: Image.Image,
        logo: Image.Image | None = None,
        light_logo_plate: bool | None = None,
    ) -> Image.Image:
        canvas = self.renderer.prepare_background(background)
        canvas = self.renderer.apply_gradient(canvas)
        canvas = self.renderer.apply_vignette(canvas)
        self.renderer.draw_frame(canvas)
        custom_logo = logo is not None
        if logo is None:
            with Image.open(HERO_LOGO_PATH) as asset:
                logo = asset.convert("RGBA")
        light_plate = custom_logo if light_logo_plate is None else light_logo_plate
        logo_bottom = self.renderer.place_logo(
            canvas, logo, HERO_LAYOUT["logo"], light_plate=light_plate
        )
        rule_y = logo_bottom + LOGO_RULE_GAP
        rule_left = (canvas.width - LOGO_RULE_WIDTH) // 2
        ImageDraw.Draw(canvas, "RGBA").line(
            (rule_left, rule_y, rule_left + LOGO_RULE_WIDTH, rule_y),
            fill=(*ImageColor.getrgb(COLORS["frame"]), 180),
        )

        self._render_text(canvas, "title", content.main_title.upper(), "heading", 36, "heading")
        self._render_text(canvas, "subtitle", content.subtitle, "editorial", 24, "subtitle")
        self._render_text(
            canvas, "kicker", content.kicker.upper() if content.kicker else None,
            "body_bold", 16, "gold",
        )
        self._render_text(canvas, "tagline", content.tagline, "editorial_italic", 18, "subtitle")
        footer_rule_y = self._render_footer(canvas, content)
        self._render_activities(canvas, content, footer_rule_y)
        return canvas

    def _render_text(
        self,
        canvas: Image.Image,
        area: str,
        text: str | None,
        font_role: str,
        min_size: int,
        color: str,
    ) -> None:
        self.renderer.draw_fitted_text(
            canvas, text, HERO_LAYOUT[area], font_role, HERO_FONT_SIZES[area], min_size,
            COLORS[color],
        )

    def _render_activities(
        self,
        canvas: Image.Image,
        content: HeroCoverContent,
        footer_rule_y: int | None,
    ) -> None:
        box = HERO_LAYOUT["activities"]
        if footer_rule_y is not None:
            left, top, right, bottom = box
            footer_edge = footer_rule_y - ACTIVITIES_FOOTER_GAP
            box = (left, footer_edge - (bottom - top), right, footer_edge)

        self.renderer.draw_fitted_text(
            canvas, "  •  ".join(content.activities), box, "editorial_semibold",
            HERO_FONT_SIZES["activities"], 20, COLORS["heading"],
            vertical_alignment="bottom" if footer_rule_y is not None else "center",
        )

    def _render_footer(self, canvas: Image.Image, content: HeroCoverContent) -> int | None:
        date_and_time = "  •  ".join(
            value for value in (content.event_date, content.event_time) if value
        )
        details = "\n".join(value for value in (date_and_time, content.location) if value)
        reservation = "\n".join(
            value for value in (content.price, content.contact, content.registration_url)
            if value
        )
        if not (details or reservation):
            return

        left, rule_top, right, _ = FOOTER_RULE
        with Image.new("RGBA", (canvas.width, FOOTER_BOTTOM - rule_top)) as footer:
            self._render_footer_column(footer, "details", "EVENT DETAILS", details, "left")
            self._render_footer_column(footer, "reservation", "RESERVASI", reservation, "right")

            text_bottom = footer.getbbox()[3]
            footer_top = FOOTER_BOTTOM - text_bottom
            canvas.paste(footer, (0, footer_top), footer)

        ImageDraw.Draw(canvas, "RGBA").line(
            (left, footer_top, right, footer_top),
            fill=(*ImageColor.getrgb(COLORS["frame"]), 150),
        )
        return footer_top

    def _render_footer_column(
        self,
        canvas: Image.Image,
        area: str,
        heading: str,
        text: str,
        alignment: str,
    ) -> None:
        if not text:
            return

        x1, y1, x2, y2 = HERO_LAYOUT[area]
        rule_top = FOOTER_RULE[1]
        y1 -= rule_top
        y2 -= rule_top
        self.renderer.draw_fitted_text(
            canvas, heading, (x1, y1, x2, y1 + 33), "body_bold",
            HERO_FONT_SIZES[area], 16, COLORS["gold"], alignment,
        )
        self.renderer.draw_fitted_text(
            canvas, text, (x1, y1 + 41, x2, y2), "body_medium",
            24, 14, COLORS["body"], alignment, vertical_alignment="top",
        )

    def compose_file(
        self,
        content: HeroCoverContent,
        background_path: str | Path,
        logo_path: str | Path | None,
        output_path: str | Path,
        light_logo_plate: bool | None = None,
    ) -> Path:
        output_path = Path(output_path)
        if output_path.suffix.lower() != ".png":
            raise ValueError("Poster output must use the PNG extension.")
        source_logo = HERO_LOGO_PATH if logo_path is None else Path(logo_path)
        if output_path.resolve() in {Path(background_path).resolve(), source_logo.resolve()}:
            raise ValueError("Output path must differ from the input image paths.")

        with ExitStack() as images:
            background = images.enter_context(Image.open(background_path))
            logo = images.enter_context(Image.open(logo_path)) if logo_path is not None else None
            poster = self.compose(content, background, logo, light_logo_plate)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        poster.save(output_path, format="PNG")
        return output_path
