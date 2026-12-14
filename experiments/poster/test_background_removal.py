import argparse
import time
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

from app.services.background_remover import (
    BackgroundRemover,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "experiments"
    / "poster"
)

THEME_BACKGROUNDS = {
    "heritage_beige": "#D8CBB4",
    "forest_harvest": "#C5B77A",
    "golden_heritage": "#C39338",
    "tropical_culture": "#D8B78E",
}


def find_latest_illustration() -> Path:
    """Find the latest generated illustration."""

    files = list(
        OUTPUT_DIR.glob("illustration_*.png")
    )

    if not files:
        raise FileNotFoundError(
            "No generated illustrations found."
        )

    return max(
        files,
        key=lambda path: path.stat().st_mtime,
    )


def create_preview(
    image_path: Path,
    output_path: Path,
) -> None:
    """Preview transparent artwork on all brand themes."""

    cell_size = 540

    preview = Image.new(
        "RGB",
        (cell_size * 2, cell_size * 2),
        "white",
    )

    with Image.open(image_path) as image:
        artwork = image.convert("RGBA")

    artwork = ImageOps.contain(
        artwork,
        (460, 460),
        method=Image.Resampling.LANCZOS,
    )

    for index, (theme, color) in enumerate(
        THEME_BACKGROUNDS.items()
    ):
        cell = Image.new(
            "RGBA",
            (cell_size, cell_size),
            color,
        )

        x = (cell_size - artwork.width) // 2
        y = (500 - artwork.height) // 2

        cell.alpha_composite(
            artwork,
            dest=(x, y),
        )

        draw = ImageDraw.Draw(cell)

        draw.text(
            (cell_size // 2, 515),
            theme,
            fill="#30291F",
            anchor="mm",
        )

        column = index % 2
        row = index // 2

        preview.paste(
            cell.convert("RGB"),
            (
                column * cell_size,
                row * cell_size,
            ),
        )

    preview.save(
        output_path,
        format="PNG",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Test illustration background removal."
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--threshold",
        type=int,
        default=235,
    )

    parser.add_argument(
        "--feather",
        type=float,
        default=0.5,
    )

    args = parser.parse_args()

    input_path = (
        args.input
        if args.input is not None
        else find_latest_illustration()
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_path = (
        OUTPUT_DIR
        / f"transparent_{timestamp}.png"
    )

    preview_path = (
        OUTPUT_DIR
        / f"background_preview_{timestamp}.png"
    )

    print("=" * 60)
    print("ILLUSTRATION BACKGROUND REMOVAL")
    print("=" * 60)

    print(f"Input: {input_path}")
    print(f"Threshold: {args.threshold}")
    print(f"Feather radius: {args.feather}")

    with Image.open(input_path) as image:
        print(f"Original size: {image.size}")
        print(f"Original mode: {image.mode}")

    remover = BackgroundRemover(
        threshold=args.threshold,
        feather_radius=args.feather,
    )

    start_time = time.perf_counter()

    remover.remove_file(
        input_path=input_path,
        output_path=output_path,
        crop=True,
    )

    elapsed = time.perf_counter() - start_time

    with Image.open(output_path) as image:
        print(f"Output size: {image.size}")
        print(f"Output mode: {image.mode}")

        print(
            "Alpha range: "
            f"{image.getchannel('A').getextrema()}"
        )

    create_preview(
        image_path=output_path,
        output_path=preview_path,
    )

    print(f"Processing time: {elapsed:.3f} seconds")
    print(f"Transparent image: {output_path}")
    print(f"Theme preview: {preview_path}")
    print("Background removal completed.")


if __name__ == "__main__":
    main()
