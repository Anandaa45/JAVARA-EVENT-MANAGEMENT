from PIL import Image, ImageColor, ImageDraw, ImageOps

from app.schemas.poster_v2 import FeaturedEventContent, FeaturedEventType
from app.services.composers.editorial_config import (
    COLORS,
    FEATURED_DESCRIPTION_GAP,
    FEATURED_FONT_SIZES,
    FEATURED_FOOTER_BOTTOM,
    FEATURED_LAYOUT,
    LOGO_RULE_GAP,
    LOGO_RULE_WIDTH,
)
from app.services.composers.editorial_renderer import EditorialRenderer

FEATURED_EVENT_LABELS = {
    FeaturedEventType.EXCLUSIVE_DINING: "EXCLUSIVE DINING",
    FeaturedEventType.MASTERCLASS: "MASTERCLASS",
    FeaturedEventType.COOKING_DEMO: "COOKING DEMO",
    FeaturedEventType.WORKSHOP: "WORKSHOP",
    FeaturedEventType.POPUP_MARKET: "POP-UP MARKET",
    FeaturedEventType.OTHER: "ACARA UNGGULAN",
}


class FeaturedEventComposer:
    """Render the third Poster V2 carousel slide from supplied event content."""

    def __init__(self, renderer: EditorialRenderer | None = None) -> None:
        self.renderer = renderer if renderer is not None else EditorialRenderer()

    def compose(
        self,
        content: FeaturedEventContent,
        background: Image.Image,
        logo: Image.Image,
        portrait: Image.Image | None = None,
        light_logo_plate: bool = False,
    ) -> Image.Image:
        canvas = self.renderer.prepare_background(background)
        canvas = self.renderer.apply_gradient(canvas)
        canvas = self.renderer.apply_vignette(canvas)
        description = "\n".join(
            value for value in (content.description, content.additional_information) if value
        )
        footer_rule_y = self._render_footer(canvas, content)
        if portrait is not None:
            self._place_portrait(canvas, portrait, footer_rule_y, bool(description))

        self.renderer.draw_frame(canvas)
        logo_bottom = self.renderer.place_logo(
            canvas, logo, FEATURED_LAYOUT["logo"], light_plate=light_logo_plate
        )
        rule_y = logo_bottom + LOGO_RULE_GAP
        rule_x = (canvas.width - LOGO_RULE_WIDTH) // 2
        ImageDraw.Draw(canvas, "RGBA").line(
            (rule_x, rule_y, rule_x + LOGO_RULE_WIDTH, rule_y),
            fill=(*ImageColor.getrgb(COLORS["frame"]), 180),
        )

        self._render_text(
            canvas, "category", FEATURED_EVENT_LABELS[content.event_type],
            "body_bold", 14, "gold",
        )
        self._render_text(canvas, "title", content.title.upper(), "heading", 32, "heading")
        self._render_text(
            canvas, "subtitle", content.subtitle, "editorial_italic", 22, "subtitle",
        )
        if content.speakers:
            speakers = "Bersama " + " • ".join(content.speakers)
            self._render_text(canvas, "speakers", speakers, "body", 14, "body")

        if footer_rule_y is None:
            self._render_text(canvas, "description", description, "body", 15, "body")
        else:
            left, top, right, bottom = FEATURED_LAYOUT["description"]
            description_bottom = footer_rule_y - FEATURED_DESCRIPTION_GAP
            box = (left, description_bottom - (bottom - top), right, description_bottom)
            self.renderer.draw_fitted_text(
                canvas, description, box, "body", FEATURED_FONT_SIZES["description"],
                15, COLORS["body"], vertical_alignment="bottom",
            )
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
            canvas, text, FEATURED_LAYOUT[area], font_role,
            FEATURED_FONT_SIZES[area], min_size, COLORS[color],
        )

    @staticmethod
    def _place_portrait(
        canvas: Image.Image,
        portrait: Image.Image,
        footer_rule_y: int | None,
        shade_description: bool,
    ) -> None:
        rgba = ImageOps.exif_transpose(portrait).convert("RGBA")
        alpha = rgba.getchannel("A")
        minimum_alpha, maximum_alpha = alpha.getextrema()
        if maximum_alpha == 0:
            raise ValueError("Portrait image is fully transparent.")
        if minimum_alpha == 255:
            raise ValueError("Portrait must have a transparent background.")

        left, top, right, bottom = FEATURED_LAYOUT["portrait"]
        if footer_rule_y is not None:
            bottom = footer_rule_y
        portrait = ImageOps.contain(
            rgba.crop(alpha.getbbox()), (right - left, bottom - top),
            method=Image.Resampling.LANCZOS,
        )
        portrait_rgb = portrait.convert("RGB")
        if shade_description:
            # Keep the face bright and fade the lower part behind the description.
            fade_start = max(0, portrait.height - 180)
            fade_span = max(1, portrait.height - 1 - fade_start)
            fade = Image.new("L", (1, portrait.height))
            fade.putdata([
                round(205 * max(0, y - fade_start) / fade_span)
                for y in range(portrait.height)
            ])
            portrait_rgb = Image.composite(
                Image.new("RGB", portrait.size, COLORS["background"]),
                portrait_rgb,
                fade.resize(portrait.size),
            )

        x = (left + right - portrait.width) // 2
        canvas.paste(portrait_rgb, (x, bottom - portrait.height), portrait.getchannel("A"))

    def _render_footer(self, canvas: Image.Image, content: FeaturedEventContent) -> int | None:
        details = "\n".join(
            value for value in (content.event_date, content.event_time, content.location) if value
        )
        if not (details or content.price or content.contact):
            return None

        rule_min_y = FEATURED_LAYOUT["details"][1] - 20
        left, _, right, layout_bottom = FEATURED_LAYOUT["details"]
        boxes = {}
        for area in ("details", "price", "reservation"):
            x1, y1, x2, y2 = FEATURED_LAYOUT[area]
            boxes[area] = (x1, y1 - rule_min_y, x2, y2 - rule_min_y)

        with Image.new("RGBA", (canvas.width, layout_bottom - rule_min_y)) as footer:
            if details:
                x1, y1, x2, y2 = boxes["details"]
                self.renderer.draw_fitted_text(
                    footer, "INFORMASI ACARA", (x1, y1, x2, y1 + 28),
                    "body_semibold", FEATURED_FONT_SIZES["details"], 15, COLORS["gold"],
                    "left", vertical_alignment="top",
                )
                self.renderer.draw_fitted_text(
                    footer, details, (x1, y1 + 34, x2, y2),
                    "body_semibold", FEATURED_FONT_SIZES["details"], 15, COLORS["body"],
                    "left", vertical_alignment="top",
                )
            if content.price:
                self.renderer.draw_fitted_text(
                    footer, content.price, boxes["price"], "editorial_bold",
                    FEATURED_FONT_SIZES["price"], 20, COLORS["gold"], "right",
                    vertical_alignment="top",
                )
            if content.contact:
                contact_box = boxes["reservation"] if content.price else boxes["price"]
                self.renderer.draw_fitted_text(
                    footer, f"RESERVASI\n{content.contact}", contact_box,
                    "body_semibold", FEATURED_FONT_SIZES["reservation"], 14, COLORS["body"],
                    "right", vertical_alignment="top",
                )

            footer_y = FEATURED_FOOTER_BOTTOM - footer.getbbox()[3]
            canvas.paste(footer, (0, footer_y), footer)

        ImageDraw.Draw(canvas, "RGBA").line(
            (left, footer_y, FEATURED_LAYOUT["reservation"][2], footer_y),
            fill=(*ImageColor.getrgb(COLORS["frame"]), 120),
        )
        return footer_y
