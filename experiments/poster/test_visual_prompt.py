import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from app.schemas.poster import PosterRequest

from app.services.visual_prompt_generator import (
    VisualPromptGenerator,
)


ROOT_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    ROOT_DIR
    / "outputs"
    / "experiments"
    / "poster"
)


def main():

    parser = argparse.ArgumentParser()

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

    request = PosterRequest(
        event_name="Future Table: Warisan Pangan Nusantara",
        description=(
            "Pengalaman kuliner yang mengangkat "
            "keberagaman pangan lokal Indonesia "
            "dan pengetahuan tradisional masyarakat."
        ),
        event_date="2026-12-28",
        location="Jakarta",
        activities=[
            "Communal dining",
            "Pengenalan bahan pangan lokal",
            "Diskusi mengenai warisan pangan",
        ],
        theme=args.theme,
    )

    print("Generating visual prompt...")

    start = perf_counter()

    generator = VisualPromptGenerator()

    result = generator.generate(request)

    latency_ms = round(
        (perf_counter() - start) * 1000,
        2,
    )

    print("\nVISUAL PROMPT RESULT")

    print(result.model_dump_json(indent=2))

    print(f"\nLatency: {latency_ms} ms")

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
        / f"visual_prompt_{timestamp}.json"
    )

    record = {
        "timestamp": now.isoformat(),
        "request": request.model_dump(mode="json"),
        "response": result.model_dump(mode="json"),
        "latency_ms": latency_ms,
    }

    output_path.write_text(
        json.dumps(
            record,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"\n[OK] Saved: {output_path}")


if __name__ == "__main__":
    main()
