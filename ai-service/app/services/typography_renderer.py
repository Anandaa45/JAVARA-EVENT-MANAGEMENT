from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from app.core.poster_layout import BoundingBox


@dataclass(frozen=True)
class TextLayoutResult:
    """Result of a fitted text layout."""

    text: str
    font_size: int
    width: int
    height: int


class TypographyRenderer:
    """Render fitted text inside fixed poster regions."""

    def _measure(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        font: ImageFont.FreeTypeFont,
        spacing: int = 0,
    ) -> tuple[int, int]:
        """Measure the rendered text dimensions."""

        bbox = draw.multiline_textbbox(
            (0, 0),
            text,
            font=font,
            spacing=spacing,
            align="center",
        )

        return (
            bbox[2] - bbox[0],
            bbox[3] - bbox[1],
        )

    def _split_long_word(
        self,
        draw: ImageDraw.ImageDraw,
        word: str,
        font: ImageFont.FreeTypeFont,
        max_width: int,
    ) -> list[str]:
        """Split a word that exceeds the available width."""

        chunks = []
        current = ""

        for character in word:
            candidate = current + character

            width, _ = self._measure(
                draw,
                candidate,
                font,
            )

            if current and width > max_width:
                chunks.append(current)
                current = character
            else:
                current = candidate

        if current:
            chunks.append(current)

        return chunks

    def _wrap_text(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        font: ImageFont.FreeTypeFont,
        max_width: int,
    ) -> str:
        """Wrap text without exceeding the target width."""

        lines = []

        for paragraph in text.splitlines():
            words = paragraph.split()

            if not words:
                lines.append("")
                continue

            current_line = ""

            for word in words:
                word_width, _ = self._measure(
                    draw,
                    word,
                    font,
                )

                if word_width > max_width:
                    if current_line:
                        lines.append(current_line)
                        current_line = ""

                    chunks = self._split_long_word(
                        draw,
                        word,
                        font,
                        max_width,
                    )

                    lines.extend(chunks[:-1])
                    current_line = chunks[-1]
                    continue

                candidate = (
                    f"{current_line} {word}"
                    if current_line
                    else word
                )

                width, _ = self._measure(
                    draw,
                    candidate,
                    font,
                )

                if width <= max_width:
                    current_line = candidate
                else:
                    if current_line:
                        lines.append(current_line)

                    current_line = word

            if current_line:
                lines.append(current_line)

        return "\n".join(lines)

    def fit_text(
        self,
        text: str,
        font_path: str | Path,
        box: BoundingBox,
        max_font_size: int,
        min_font_size: int,
        spacing: int = 8,
    ) -> TextLayoutResult:
        """Find the largest font size that fits the box."""

        text = text.strip()

        if not text:
            raise ValueError("Text cannot be empty.")

        x1, y1, x2, y2 = box

        max_width = x2 - x1
        max_height = y2 - y1

        if max_width <= 0 or max_height <= 0:
            raise ValueError("Invalid text bounding box.")

        if not 1 <= min_font_size <= max_font_size:
            raise ValueError("Invalid font size range.")

        scratch = Image.new("RGB", (1, 1))
        draw = ImageDraw.Draw(scratch)

        for size in range(
            max_font_size,
            min_font_size - 1,
            -1,
        ):
            font = ImageFont.truetype(
                str(font_path),
                size=size,
            )

            wrapped_text = self._wrap_text(
                draw,
                text,
                font,
                max_width,
            )

            width, height = self._measure(
                draw,
                wrapped_text,
                font,
                spacing,
            )

            if (
                width <= max_width
                and height <= max_height
            ):
                return TextLayoutResult(
                    text=wrapped_text,
                    font_size=size,
                    width=width,
                    height=height,
                )

        raise ValueError(
            "Text does not fit inside the bounding box."
        )

    def render(
        self,
        image: Image.Image,
        text: str,
        font_path: str | Path,
        box: BoundingBox,
        color: str,
        max_font_size: int,
        min_font_size: int,
        spacing: int = 8,
    ) -> TextLayoutResult:
        """Render centered text inside a bounding box."""

        result = self.fit_text(
            text=text,
            font_path=font_path,
            box=box,
            max_font_size=max_font_size,
            min_font_size=min_font_size,
            spacing=spacing,
        )

        font = ImageFont.truetype(
            str(font_path),
            size=result.font_size,
        )

        draw = ImageDraw.Draw(image)

        bbox = draw.multiline_textbbox(
            (0, 0),
            result.text,
            font=font,
            spacing=spacing,
            align="center",
        )

        x1, y1, x2, y2 = box

        x = (
            x1
            + (x2 - x1 - result.width) / 2
            - bbox[0]
        )

        y = (
            y1
            + (y2 - y1 - result.height) / 2
            - bbox[1]
        )

        draw.multiline_text(
            (x, y),
            result.text,
            font=font,
            fill=color,
            spacing=spacing,
            align="center",
        )

        return result
