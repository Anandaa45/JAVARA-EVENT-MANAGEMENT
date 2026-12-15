import json

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from app.core.config import get_settings


ROOT_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    ROOT_DIR
    / "outputs"
    / "experiments"
    / "gemini"
)


def save_experiment(
    experiment_name: str,
    payload: dict,
) -> Path:

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    now = datetime.now(timezone.utc)

    timestamp = now.strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    run_id = uuid4().hex[:8]

    filename = (
        f"{experiment_name}_"
        f"{timestamp}_{run_id}.json"
    )

    output_path = OUTPUT_DIR / filename

    settings = get_settings()

    record = {
        "experiment": experiment_name,
        "run_id": run_id,
        "timestamp": now.isoformat(),
        "configuration": settings.get_summary(),
        "payload": payload,
    }

    output_path.write_text(
        json.dumps(
            record,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    return output_path


def print_section(title: str) -> None:

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def print_json(data: dict) -> None:

    print(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
        )
    )
