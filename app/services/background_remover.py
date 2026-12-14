from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter


class BackgroundRemover:
    """Remove white backgrounds from visual assets."""

    def __init__(
        self,
        threshold: int = 140,
        feather_radius: float = 0.5,
    ):
        if not 0 <= threshold <= 255:
            raise ValueError(
                "Threshold must be between 0 and 255."
            )

        if feather_radius < 0:
            raise ValueError(
                "Feather radius cannot be negative."
            )

        self.threshold = threshold
        self.feather_radius = feather_radius

    def _build_background_mask(
        self,
        image: Image.Image,
    ) -> Image.Image:
        """Identify edge-connected white background."""

        rgb = image.convert("RGB")

        red, green, blue = rgb.split()

        minimum_channel = ImageChops.darker(
            ImageChops.darker(red, green),
            blue,
        )

        candidate_mask = minimum_channel.point(
            lambda value: (
                255 if value >= self.threshold else 0
            )
        )

        width, height = image.size

        # Add a connected border around the image.
        padded_mask = Image.new(
            "L",
            (width + 2, height + 2),
            255,
        )

        padded_mask.paste(
            candidate_mask,
            (1, 1),
        )

        # Mark only white regions connected to the border.
        ImageDraw.floodfill(
            padded_mask,
            xy=(0, 0),
            value=128,
            thresh=0,
        )

        connected_mask = padded_mask.crop(
            (1, 1, width + 1, height + 1)
        )

        background_mask = connected_mask.point(
            lambda value: (
                255 if value == 128 else 0
            )
        )

        return background_mask

    def remove(
        self,
        image: Image.Image,
        crop: bool = True,
    ) -> Image.Image:
        """Return an RGBA image with transparent background."""

        rgba = image.convert("RGBA")

        original_alpha = rgba.getchannel("A")

        # Preserve assets that already have transparency.
        if original_alpha.getextrema()[0] < 255:
            result = rgba.copy()

        else:
            background_mask = (
                self._build_background_mask(rgba)
            )

            foreground_mask = ImageChops.invert(
                background_mask
            )

            if self.feather_radius > 0:
                foreground_mask = foreground_mask.filter(
                    ImageFilter.GaussianBlur(
                        radius=self.feather_radius
                    )
                )

            result = rgba.copy()

            result.putalpha(
                ImageChops.multiply(
                    original_alpha,
                    foreground_mask,
                )
            )

        bounding_box = result.getchannel("A").getbbox()

        if bounding_box is None:
            raise ValueError(
                "Background removal produced an empty image."
            )

        if crop:
            result = result.crop(bounding_box)

        return result

    def remove_file(
        self,
        input_path: str | Path,
        output_path: str | Path,
        crop: bool = True,
    ) -> Path:
        """Remove a file background and save it as PNG."""

        input_path = Path(input_path)
        output_path = Path(output_path)

        if not input_path.is_file():
            raise FileNotFoundError(
                f"Input image not found: {input_path}"
            )

        if input_path.resolve() == output_path.resolve():
            raise ValueError(
                "Output path must differ from input path."
            )

        with Image.open(input_path) as image:
            image.load()

            result = self.remove(
                image=image,
                crop=crop,
            )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        result.save(
            output_path,
            format="PNG",
        )

        return output_path
