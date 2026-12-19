from math import hypot
from typing import Literal
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps
from app.services.composers.editorial_config import (
    COLORS,
    FONT_DIR,
    FONTS,
    FRAME_MARGIN,
    FRAME_WIDTH,
    HERO_LOGO_PATH,
    POSTER_SIZE,
)
from app.services.typography_renderer import TypographyRenderer

class EditorialRenderer:
    def __init__(self) -> None:
        self._typography = TypographyRenderer()

    def load_font(self, role: str, size: int) -> ImageFont.FreeTypeFont:
        return ImageFont.truetype(str(FONT_DIR / FONTS[role]), size=size)

    def validate_assets(self) -> None:
        """Fail at startup if the shared Poster V2 logo or fonts cannot be used."""
        with Image.open(HERO_LOGO_PATH) as logo:
            if logo.format != "PNG":
                raise ValueError(f"Poster V2 logo must be a PNG: {HERO_LOGO_PATH}")
            with logo.convert("RGBA") as rgba:
                if rgba.getbbox() is None:
                    raise ValueError(f"Poster V2 logo is empty: {HERO_LOGO_PATH}")

        for role, filename in FONTS.items():
            font_path = FONT_DIR / filename
            if not font_path.is_file():
                raise FileNotFoundError(f"Missing Poster V2 font: {font_path}")
            try:
                self.load_font(role, 16)
            except OSError as error:
                raise ValueError(f"Invalid Poster V2 font: {font_path}") from error

    def prepare_background(self, image: Image.Image) -> Image.Image:
        return ImageOps.fit(
            ImageOps.exif_transpose(image).convert("RGB"),
            POSTER_SIZE,
            method=Image.Resampling.LANCZOS,
        )

    def apply_gradient(self, image: Image.Image) -> Image.Image:
        stops = ((0.0, 235), (0.26, 140), (0.50, 30), (0.70, 97), (1.0, 242))
        values = []
        for y in range(image.height):
            position = y / max(1, image.height - 1)
            for (start, low), (end, high) in zip(stops, stops[1:]):
                if position <= end:
                    ratio = (position - start) / (end - start)
                    values.append(round(low + (high - low) * ratio))
                    break

        mask = Image.new("L", (1, image.height))
        mask.putdata(values)
        overlay = Image.new("RGB", image.size, COLORS["overlay"])
        return Image.composite(overlay, image, mask.resize(image.size))

    def apply_vignette(self, image: Image.Image) -> Image.Image:
        width, height = 108, 135
        center_x, center_y = width / 2, height * 0.54
        max_distance = hypot(center_x, center_y)
        pixels = [
            round(15 + 135 * (hypot(x - center_x, y - center_y) / max_distance) ** 2)
            for y in range(height)
            for x in range(width)
        ]
        mask = Image.new("L", (width, height))
        mask.putdata(pixels)
        overlay = Image.new("RGB", image.size, COLORS["background"])
        return Image.composite(
            overlay, image, mask.resize(image.size, Image.Resampling.BICUBIC)
        )

    def draw_frame(self, canvas: Image.Image) -> None:
        draw = ImageDraw.Draw(canvas, "RGBA")
        draw.rectangle(
            (
                FRAME_MARGIN,
                FRAME_MARGIN,
                canvas.width - FRAME_MARGIN - 1,
                canvas.height - FRAME_MARGIN - 1,
            ),
            outline=(*ImageColor.getrgb(COLORS["frame"]), 100),
            width=FRAME_WIDTH,
        )

    def place_logo(
        self,
        canvas: Image.Image,
        logo: Image.Image,
        box: tuple[int, int, int, int],
        light_plate: bool = True,
    ) -> int:
        x1, y1, x2, y2 = box
        logo = ImageOps.contain(
            logo.convert("RGBA"),
            (x2 - x1 - 6, y2 - y1 - 6),
            method=Image.Resampling.LANCZOS,
        )
        x = (x1 + x2 - logo.width) // 2
        y = (y1 + y2 - logo.height) // 2

        if light_plate:
            ImageDraw.Draw(canvas).rounded_rectangle(
                (x - 12, y - 10, x + logo.width + 11, y + logo.height + 9),
                radius=6,
                fill=COLORS["heading"],
            )
        canvas.paste(logo, (x, y), logo)
        if light_plate:
            return y + logo.height + 10
        bounds = logo.getbbox()
        return y + (bounds[3] if bounds else logo.height)

    def draw_fitted_text(
        self,
        canvas: Image.Image,
        text: str | None,
        box: tuple[int, int, int, int],
        font_role: str,
        max_size: int,
        min_size: int,
        color: str,
        alignment: str = "center",
        *,
        vertical_alignment: Literal["top", "center", "bottom"] = "center",
    ) -> int | None:
        if not text or not text.strip():
            return None
        if alignment not in {"left", "center", "right"}:
            raise ValueError(f"Invalid text alignment: {alignment}")

        x1, y1, x2, y2 = box
        fit_box = (x1, y1, x2 - 1, y2 - 2)
        available_width, available_height = fit_box[2] - x1, fit_box[3] - y1
        draw = ImageDraw.Draw(canvas)
        font_path = FONT_DIR / FONTS[font_role]

        while max_size >= min_size:
            spacing = max(3, round(max_size * 0.12))
            layout = self._typography.fit_text(
                text, font_path, fit_box, max_size, min_size, spacing=spacing
            )
            font = self.load_font(font_role, layout.font_size)
            left, top, right, bottom = draw.multiline_textbbox(
                (0, 0), layout.text, font=font, spacing=spacing, align=alignment
            )
            free_width = available_width - (right - left)
            free_height = available_height - (bottom - top)
            if free_width >= 0 and free_height >= 0:
                horizontal_offset = {"left": 0, "center": free_width / 2, "right": free_width}
                x = x1 - left + horizontal_offset[alignment]
                vertical_offset = {
                    "top": 0,
                    "center": free_height / 2,
                    "bottom": free_height,
                }
                y = y1 - top + vertical_offset[vertical_alignment]
                draw.multiline_text(
                    (x + 1, y + 2), layout.text, font=font, fill=COLORS["shadow"],
                    spacing=spacing, align=alignment,
                )
                draw.multiline_text(
                    (x, y), layout.text, font=font, fill=color, spacing=spacing,
                    align=alignment,
                )
                return layout.font_size

            max_size = layout.font_size - 1

        raise ValueError(f"Text cannot fit within box: {box}")
