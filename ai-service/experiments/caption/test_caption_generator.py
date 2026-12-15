import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from app.core.exceptions import JavaraAIError
from app.schemas.caption import CaptionRequest

from app.services.caption_generator import (
    CaptionGenerator,
)


ROOT_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    ROOT_DIR
    / "outputs"
    / "experiments"
    / "caption"
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--style",
        choices=[
            "auto",
            "cultural_storytelling",
            "curated_experience",
            "informative_announcement",
        ],
        default="auto",
    )

    args = parser.parse_args()

    request = CaptionRequest(
        event_name="Future Table: Warisan Pangan Nusantara",
        description=(
            "Pengalaman kuliner yang mengangkat "
            "keberagaman pangan lokal Indonesia "
            "dan pengetahuan tradisional masyarakat "
            "dalam mengolah bahan pangan."
        ),
        event_date="2026-12-28",
        location="Jakarta",
        activities=[
            "Communal dining",
            "Pengenalan bahan pangan lokal",
            "Diskusi mengenai warisan pangan",
        ],
        style=args.style,
    )

    print("=" * 60)
    print("JAVARA - CAPTION GENERATOR MVP")
    print("=" * 60)

    print("\nEVENT INPUT")

    print(
        request.model_dump_json(
            indent=2
        )
    )

    print("\nGenerating caption...")

    try:

        start_time = perf_counter()

        generator = CaptionGenerator()

        response = generator.generate(
            request
        )

        latency_ms = round(
            (perf_counter() - start_time) * 1000,
            2,
        )

    except JavaraAIError as error:

        print(
            f"\n[FAILED] "
            f"{type(error).__name__}: {error}"
        )

        raise SystemExit(1) from None

    print("\n" + "=" * 60)
    print("GENERATED CAPTION")
    print("=" * 60)

    print(response.data.caption)

    print("\n" + "=" * 60)
    print("GENERATION INFORMATION")
    print("=" * 60)

    print(f"Requested style: {request.style}")
    print(f"Selected style: {response.data.style}")
    print(f"Latency: {latency_ms} ms")

    print("\nAPI RESPONSE")

    print(
        response.model_dump_json(
            indent=2
        )
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    now = datetime.now(timezone.utc)

    timestamp = now.strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_path = (
        OUTPUT_DIR
        / f"caption_{args.style}_{timestamp}.json"
    )

    record = {
        "timestamp": now.isoformat(),
        "request": request.model_dump(
            mode="json"
        ),
        "response": response.model_dump(
            mode="json"
        ),
        "latency_ms": latency_ms,
    }

    output_path.write_text(
        json.dumps(
            record,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(f"\n[OK] Saved: {output_path}")

    print(
        "\n[OK] Caption generation completed."
    )


if __name__ == "__main__":
    main()
