import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from PIL import Image

from app.clients.image_client import (
    ImageGenerationClient,
)

from app.schemas.poster import (
    VisualPromptOutput,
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
        "--prompt-file",
        type=Path,
        default=None,
    )

    args = parser.parse_args()

    if args.prompt_file is not None:

        prompt_file = args.prompt_file

    else:

        files = sorted(
            OUTPUT_DIR.glob("visual_prompt_*.json"),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )

        if not files:

            raise SystemExit(
                "No visual prompt experiment found."
            )

        prompt_file = files[0]

    record = json.loads(
        prompt_file.read_text(
            encoding="utf-8"
        )
    )

    visual_prompt = (
        VisualPromptOutput.model_validate(
            record["response"]
        )
    )

    now = datetime.now(timezone.utc)

    timestamp = now.strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_path = (
        OUTPUT_DIR
        / f"illustration_{timestamp}.png"
    )

    print(f"Prompt file: {prompt_file}")

    print(f"Theme: {visual_prompt.theme}")

    print("\nGenerating illustration...")

    start = perf_counter()

    with ImageGenerationClient() as client:

        model = client.model

        saved_path = client.generate(
            prompt=(
                visual_prompt.illustration_prompt
            ),
            negative_prompt=(
                visual_prompt.negative_prompt
            ),
            output_path=output_path,
        )

    latency_ms = round(
        (perf_counter() - start) * 1000,
        2,
    )

    with Image.open(saved_path) as image:

        width, height = image.size

        mode = image.mode

    metadata = {
        "timestamp": now.isoformat(),
        "model": model,
        "theme": visual_prompt.theme,
        "prompt_file": str(prompt_file),
        "image_path": str(saved_path),
        "width": width,
        "height": height,
        "mode": mode,
        "latency_ms": latency_ms,
    }

    metadata_path = saved_path.with_suffix(
        ".json"
    )

    metadata_path.write_text(
        json.dumps(
            metadata,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\nIMAGE GENERATION RESULT")

    print(json.dumps(metadata, indent=2))

    print(f"\n[OK] Image saved: {saved_path}")

    print(
        f"[OK] Metadata saved: {metadata_path}"
    )


if __name__ == "__main__":
    main()
