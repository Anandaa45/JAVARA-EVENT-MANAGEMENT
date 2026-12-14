
from datetime import date
from pathlib import Path
from PIL import Image, ImageOps
from app.core.poster_layout import BoundingBox
from app.schemas.poster import ColorTheme, PosterRequest
from app.services.template_manager import TemplateManager
from app.services.typography_renderer import TypographyRenderer


INDONESIAN_MONTHS = (
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
)


class PosterComposer:
    """Compose visual assets into a complete event poster."""

    def __init__(
        self,
        template_manager: TemplateManager | None = None,
        typography_renderer: TypographyRenderer | None = None,
    ):
        self.template_manager = (
            template_manager
            if template_manager is not None
            else TemplateManager()
        )

        self.typography_renderer = (
            typography_renderer
            if typography_renderer is not None
            else TypographyRenderer()
        )

        self.layout = self.template_manager.layout

    @staticmethod
    def format_event_date(event_date: date) -> str:
        """Format an event date using Indonesian month names."""

        month = INDONESIAN_MONTHS[event_date.month - 1]

        return (
            f"{event_date.day} "
            f"{month} "
            f"{event_date.year}"
        )

    def build_event_details(
        self,
        request: PosterRequest,
    ) -> str:
        """Build poster details from available event data."""

        details = []

        if request.event_date is not None:
            details.append(
                self.format_event_date(
                    request.event_date
                )
            )

        if request.event_time:
            details.append(request.event_time.strip())

        if request.location:
            details.append(request.location.strip())

        if request.price:
            details.append(request.price.strip())

        return "\n".join(
            detail
            for detail in details
            if detail
        )

    @staticmethod
    def _place_image(
        canvas: Image.Image,
        image: Image.Image,
        box: BoundingBox,
    ) -> None:
        """Resize and center an image while preserving its ratio."""

        x1, y1, x2, y2 = box

        box_width = x2 - x1
        box_height = y2 - y1

        if box_width <= 0 or box_height <= 0:
            raise ValueError("Invalid image bounding box.")

        rgba = image.convert("RGBA")

        bounding_box = rgba.getchannel("A").getbbox()

        if bounding_box is None:
            raise ValueError("Cannot place an empty image.")

        rgba = rgba.crop(bounding_box)

        resized = ImageOps.contain(
            rgba,
            (box_width, box_height),
            method=Image.Resampling.LANCZOS,
        )

        x = x1 + (box_width - resized.width) // 2
        y = y1 + (box_height - resized.height) // 2

        canvas.alpha_composite(
            resized,
            dest=(x, y),
        )

    def _render_title(
        self,
        canvas: Image.Image,
        request: PosterRequest,
        text_color: str,
    ) -> None:
        """Render the event title."""

        self.typography_renderer.render(
            image=canvas,
            text=request.event_name,
            font_path=(
                self.template_manager.heading_font_path
            ),
            box=self.layout.title_box,
            color=text_color,
            max_font_size=self.layout.heading_max_size,
            min_font_size=self.layout.heading_min_size,
            spacing=self.layout.heading_line_spacing,
        )

    def _render_details(
        self,
        canvas: Image.Image,
        request: PosterRequest,
        text_color: str,
    ) -> None:
        """Render available event details."""

        details = self.build_event_details(request)

        if not details:
            return

        self.typography_renderer.render(
            image=canvas,
            text=details,
            font_path=self.template_manager.body_font_path,
            box=self.layout.details_box,
            color=text_color,
            max_font_size=self.layout.body_max_size,
            min_font_size=self.layout.body_min_size,
            spacing=self.layout.body_line_spacing,
        )

    def compose(
        self,
        request: PosterRequest,
        illustration: Image.Image,
        theme: ColorTheme,
    ) -> Image.Image:
        """Compose a complete poster in memory."""

        if request.theme != "auto" and request.theme != theme:
            raise ValueError(
                "Poster theme does not match "
                "the requested theme."
            )

        if illustration.mode != "RGBA":
            raise ValueError(
                "Illustration must be an RGBA image."
            )

        alpha = illustration.getchannel("A")

        if alpha.getbbox() is None:
            raise ValueError("Illustration image is empty.")

        if alpha.getextrema()[0] == 255:
            raise ValueError(
                "Illustration must have a transparent background."
            )

        theme_config = (
            self.template_manager.get_theme_config(theme)
        )

        canvas = (
            self.template_manager.load_background(theme)
        )

        logo = self.template_manager.load_logo()

        self._place_image(
            canvas=canvas,
            image=logo,
            box=self.layout.logo_box,
        )

        self._render_title(
            canvas=canvas,
            request=request,
            text_color=theme_config.text_color,
        )

        self._place_image(
            canvas=canvas,
            image=illustration,
            box=self.layout.illustration_box,
        )

        self._render_details(
            canvas=canvas,
            request=request,
            text_color=theme_config.text_color,
        )

        return canvas.convert("RGB")

    def compose_file(
        self,
        request: PosterRequest,
        illustration_path: str | Path,
        theme: ColorTheme,
        output_path: str | Path,
    ) -> Path:
        """Compose a poster and save it as a PNG file."""

        illustration_path = Path(illustration_path)
        output_path = Path(output_path)

        if not illustration_path.is_file():
            raise FileNotFoundError(
                f"Illustration not found: {illustration_path}"
            )

        if illustration_path.resolve() == output_path.resolve():
            raise ValueError(
                "Output path must differ from illustration path."
            )

        if output_path.suffix.lower() != ".png":
            raise ValueError(
                "Poster output must use the PNG extension."
            )

        with Image.open(illustration_path) as image:
            image.load()

            illustration = image.convert("RGBA")

            poster = self.compose(
                request=request,
                illustration=illustration,
                theme=theme,
            )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        poster.save(
            output_path,
            format="PNG",
        )

        return output_path
