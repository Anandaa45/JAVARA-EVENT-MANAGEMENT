import argparse
from pathlib import Path
from PIL import Image

from app.services.background_remover import (
    BackgroundRemover,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_PATH = (
    PROJECT_ROOT
    / "assets"
    / "logos"
    / "javara_transparent.png"
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepare transparent JAVARA logo."
    )

    parser.add_argument(
        "--input",
        type=Path,
        required=True,
    )

    parser.add_argument(
        "--threshold",
        type=int,
        default=245,
    )

    args = parser.parse_args()

    input_path = args.input

    print("=" * 60)
    print("JAVARA LOGO PREPARATION")
    print("=" * 60)

    with Image.open(input_path) as image:
        print(f"Original size: {image.size}")
        print(f"Original mode: {image.mode}")

        alpha = image.convert("RGBA").getchannel("A")

        has_transparency = (
            alpha.getextrema()[0] < 255
        )

        print(
            f"Existing transparency: {has_transparency}"
        )

    remover = BackgroundRemover(
        threshold=args.threshold,
        feather_radius=0.0,
    )

    output_path = remover.remove_file(
        input_path=input_path,
        output_path=OUTPUT_PATH,
        crop=True,
    )

    with Image.open(output_path) as image:
        print(f"Output size: {image.size}")
        print(f"Output mode: {image.mode}")

        print(
            "Alpha range: "
            f"{image.getchannel('A').getextrema()}"
        )

    print(f"Output: {output_path}")
    print("Logo preparation completed.")


if __name__ == "__main__":
    main()
