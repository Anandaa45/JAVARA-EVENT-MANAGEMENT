
import argparse
import json
import logging

from datetime import date

from app.schemas.poster import PosterRequest
from app.services.poster_generator import PosterGenerator


def build_test_request(theme: str) -> PosterRequest:
    """synthetic event req"""

    return PosterRequest(
        event_name=(
            "Future Table: Warisan Pangan Nusantara"
        ),
        description=(
            "An event celebrating Indonesian food heritage, "
            "biodiversity, traditional ingredients, and "
            "sustainable food practices."
        ),
        event_date=date(2026, 12, 28),
        event_time="18.00 WIB",
        location="Jakarta, Indonesia",
        activities=[
            "Communal dining",
            "Traditional food exploration",
            "Indonesian spice storytelling",
        ],
        theme=theme,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Test end-to-end poster generation."
    )

    parser.add_argument(
        "--theme",
        choices=[
            "auto",
            "heritage_beige",
            "forest_harvest",
            "golden_heritage",
            "tropical_culture",
        ],
        default="auto",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    request = build_test_request(
        theme=args.theme
    )

    generator = PosterGenerator()

    print("=" * 60)
    print("JAVARA END-TO-END POSTER GENERATION")
    print("=" * 60)

    print(f"Event: {request.event_name}")
    print(f"Requested theme: {request.theme}")

    result = generator.generate(
        request=request,
        keep_intermediate=True,
    )

    response = generator.build_response(result)

    metadata = {
        "request": request.model_dump(mode="json"),
        "result": result.model_dump(mode="json"),
        "response_summary": {
            "success": response.success,
            "generation_id": response.data.generation_id,
            "theme": response.data.theme,
            "width": response.data.width,
            "height": response.data.height,
            "mime_type": response.data.mime_type,
            "base64_length": len(
                response.data.image_base64
            ),
        },
    }

    metadata_path = (
        result.poster_path.parent / "metadata.json"
    )

    metadata_path.write_text(
        json.dumps(
            metadata,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("-" * 60)
    print(f"Generation ID: {result.generation_id}")
    print(f"Selected theme: {result.theme}")

    print(
        f"Visual concept: "
        f"{result.visual_prompt.visual_concept}"
    )

    print(
        f"Poster size: "
        f"{result.width} x {result.height}"
    )

    print(f"Format: {result.format}")

    print(
        f"File size: "
        f"{result.file_size_bytes / 1024:.2f} KB"
    )

    print("-" * 60)
    print("PERFORMANCE")

    for stage, latency in (
        result.timings.model_dump().items()
    ):
        print(f"{stage}: {latency:.2f} ms")

    print("-" * 60)
    print(f"Poster: {result.poster_path}")
    print(f"Metadata: {metadata_path}")

    print(
        f"Base64 response length: "
        f"{len(response.data.image_base64)}"
    )

    print("=" * 60)
    print("End-to-end poster generation completed.")


if __name__ == "__main__":
    main()
