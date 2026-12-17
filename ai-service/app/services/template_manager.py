from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageFont

from app.core.poster_layout import (
    DEFAULT_POSTER_LAYOUT,
    PosterLayout,
)
from app.schemas.poster import ColorTheme


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class ThemeConfig:
    """Visual configuration for a poster theme."""

    background_color: str
    text_color: str
    accent_color: str


THEME_CONFIGS: dict[str, ThemeConfig] = {
    "heritage_beige": ThemeConfig(
        background_color="#D8CBB4",
        text_color="#35482D",
        accent_color="#A75B43",
    ),
    "forest_harvest": ThemeConfig(
        background_color="#C5B77A",
        text_color="#35482D",
        accent_color="#873D53",
    ),
    "golden_heritage": ThemeConfig(
        background_color="#C39338",
        text_color="#30291F",
        accent_color="#F3E7CE",
    ),
    "tropical_culture": ThemeConfig(
        background_color="#D8B78E",
        text_color="#704367",
        accent_color="#35482D",
    ),
}


class TemplateManager:
    """Manage reusable poster assets and visual themes."""

    def __init__(
        self,
        assets_dir: str | Path | None = None,
        layout: PosterLayout | None = None,
    ):
        self.assets_dir = (
            Path(assets_dir)
            if assets_dir is not None
            else PROJECT_ROOT / "assets"
        )

        self.layout = (
            layout
            if layout is not None
            else DEFAULT_POSTER_LAYOUT
        )

        self.templates_dir = (
            self.assets_dir / "templates"
        )

        self.fonts_dir = (
            self.assets_dir / "fonts"
        )

        self.logo_path = (
            self.assets_dir
            / "logos"
            / "javara_transparent.png"
        )

        self.heading_font_path = (
            self.fonts_dir / "heading.ttf"
        )

        self.body_font_path = (
            self.fonts_dir / "body.ttf"
        )

    def get_theme_config(
        self,
        theme: ColorTheme,
    ) -> ThemeConfig:
        """Return the configuration for a supported theme."""

        if theme not in THEME_CONFIGS:
            raise ValueError(
                f"Unsupported poster theme: {theme}"
            )

        return THEME_CONFIGS[theme]

    def get_template_path(
        self,
        theme: ColorTheme,
    ) -> Path:
        """Return the background template path."""

        self.get_theme_config(theme)

        return self.templates_dir / f"{theme}.png"

    def load_background(
        self,
        theme: ColorTheme,
    ) -> Image.Image:
        """Load a fresh RGBA poster background."""

        path = self.get_template_path(theme)

        if not path.is_file():
            raise FileNotFoundError(
                f"Poster template not found: {path}"
            )

        with Image.open(path) as image:
            background = image.convert("RGBA")

        expected_size = (
            self.layout.width,
            self.layout.height,
        )

        if background.size != expected_size:
            raise ValueError(
                f"Invalid template size: {background.size}. "
                f"Expected: {expected_size}."
            )

        return background

    def load_logo(self) -> Image.Image:
        """Load the prepared transparent JAVARA logo."""

        if not self.logo_path.is_file():
            raise FileNotFoundError(
                f"Logo not found: {self.logo_path}"
            )

        with Image.open(self.logo_path) as image:
            logo = image.convert("RGBA")

        if logo.getchannel("A").getbbox() is None:
            raise ValueError("Logo image is empty.")

        return logo

    def get_heading_font(
        self,
        size: int,
    ) -> ImageFont.FreeTypeFont:
        """Load the heading font at the requested size."""

        return ImageFont.truetype(
            str(self.heading_font_path),
            size=size,
        )

    def get_body_font(
        self,
        size: int,
    ) -> ImageFont.FreeTypeFont:
        """Load the body font at the requested size."""

        return ImageFont.truetype(
            str(self.body_font_path),
            size=size,
        )

    def validate_assets(self) -> None:
        """Validate required assets before poster generation."""

        required_files = [
            self.logo_path,
            self.heading_font_path,
            self.body_font_path,
        ]

        required_files.extend(
            self.templates_dir / f"{theme}.png"
            for theme in THEME_CONFIGS
        )

        missing_files = [
            str(path)
            for path in required_files
            if not path.is_file()
        ]

        if missing_files:
            raise FileNotFoundError(
                "Missing poster assets:\n"
                + "\n".join(missing_files)
            )

        for theme in THEME_CONFIGS:
            self.load_background(theme)

        self.load_logo()
        self.get_heading_font(48)
        self.get_body_font(32)
