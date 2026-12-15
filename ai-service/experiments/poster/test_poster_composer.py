import argparse
import json
import time
from datetime import date, datetime
from pathlib import Path
from PIL import Image
from app.schemas.poster import PosterRequest
from app.services.poster_composer import PosterComposer
from app.services.template_manager import THEME_CONFIGS


PROJECT_ROOT = Path(__file__).resolve().parents[2]

EXPERIMENT_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "experiments"
    / "poster"
)

OUTPUT_DIR = EXPERIMENT_DIR / "composed"


def find_latest_illustration() -> Path:
    """Find the latest transparent illustration."""

    files = list(
        EXPERIMENT_DIR.glob("transparent_*.png")
    )

    if not files:
        raise FileNotFoundError(
            "No transparent illustrations found."
        )

    return max(
        files,
        key=lambda path: path.stat().st_mtime,
    )


def build_test_request(
    theme: str,
    minimal: bool = False,
) -> PosterRequest:
    """Build a synthetic poster request."""

    if minimal:
        return PosterRequest(
            event_name="Future Table",
            description=(
                "A celebration of Indonesian food heritage."
            ),
            theme=theme,
        )

    return PosterRequest(
        event_name=(
            "Future Table: Warisan Pangan Nusantara"
        ),
        description=(
            "An event celebrating Indonesian food heritage, "
            "biodiversity, and traditional ingredients."
        ),
        event_date=date(2026, 12, 28),
        event_time="18.00 WIB",
        location="Jakarta, Indonesia",
        activities=[
            "Communal dining",
            "Traditional food exploration",
        ],
        theme=theme,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Test JAVARA Poster Composer."
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--theme",
        choices=list(THEME_CONFIGS),
        default="heritage_beige",
    )

    parser.add_argument(
        "--all-themes",
        action="store_true",
    )

    parser.add_argument(
        "--minimal",
        action="store_true",
    )

    args = parser.parse_args()

    illustration_path = (
        args.input
        if args.input is not None
        else find_latest_illustration()
    )

    themes = (
        list(THEME_CONFIGS)
        if args.all_themes
        else [args.theme]
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    composer = PosterComposer()

    composer.template_manager.validate_assets()

    print("=" * 60)
    print("JAVARA POSTER COMPOSER TEST")
    print("=" * 60)

    print(f"Illustration: {illustration_path}")
    print(f"Themes: {themes}")
    print(f"Minimal request: {args.minimal}")

    for theme in themes:

        request = build_test_request(
            theme=theme,
            minimal=args.minimal,
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        output_path = (
            OUTPUT_DIR
            / f"poster_{theme}_{timestamp}.png"
        )

        metadata_path = output_path.with_suffix(".json")

        start_time = time.perf_counter()

        composer.compose_file(
            request=request,
            illustration_path=illustration_path,
            theme=theme,
            output_path=output_path,
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        with Image.open(output_path) as poster:
            width, height = poster.size
            mode = poster.mode
            image_format = poster.format

        metadata = {
            "timestamp": datetime.now().isoformat(),
            "theme": theme,
            "request": request.model_dump(mode="json"),
            "illustration_path": str(illustration_path),
            "poster_path": str(output_path),
            "width": width,
            "height": height,
            "mode": mode,
            "format": image_format,
            "file_size_bytes": output_path.stat().st_size,
            "latency_ms": round(latency_ms, 2),
        }

        metadata_path.write_text(
            json.dumps(
                metadata,
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        print("-" * 60)
        print(f"Theme: {theme}")
        print(f"Poster size: {width} x {height}")
        print(f"Poster mode: {mode}")
        print(f"Poster format: {image_format}")
        print(f"Latency: {latency_ms:.2f} ms")
        print(f"Output: {output_path}")
        print(f"Metadata: {metadata_path}")

    print("=" * 60)
    print("Poster composition completed.")


if __name__ == "__main__":
    main()
