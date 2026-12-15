
import json

from statistics import mean

from experiments.gemini.experiment_utils import (
    OUTPUT_DIR,
    print_section,
    print_json,
    save_experiment,
)


GENERATION_EXPERIMENTS = {
    "text_generation",
    "structured_generation",
}


def load_generation_records() -> list[dict]:

    records = []

    for path in sorted(
        OUTPUT_DIR.glob("*.json")
    ):

        try:

            record = json.loads(
                path.read_text(
                    encoding="utf-8"
                )
            )

        except (OSError, json.JSONDecodeError):

            print(
                f"[WARNING] Skipped: {path.name}"
            )

            continue

        if (
            record.get("experiment")
            not in GENERATION_EXPERIMENTS
        ):

            continue

        records.append(record)

    return records


def summarize_metric(
    rows: list[dict],
    field: str,
) -> dict:

    values = [
        row[field]
        for row in rows
        if row.get(field) is not None
    ]

    return {
        "available_records": len(values),
        "missing_records": len(rows) - len(values),
        "sum": sum(values) if values else None,
        "average": (
            round(mean(values), 2)
            if values
            else None
        ),
    }


def main():

    print_section(
        "JAVARA - TOKEN USAGE ANALYSIS"
    )

    records = load_generation_records()

    if not records:

        print(
            "[FAILED] No generation experiments found."
        )

        raise SystemExit(1)

    rows = []

    for record in records:

        result = record["payload"]["result"]

        usage = result.get("usage") or {}

        row = {
            "run_id": record["run_id"],
            "experiment": record["experiment"],
            "model": result["model"],
            "input_tokens": usage.get(
                "input_tokens"
            ),
            "output_tokens": usage.get(
                "output_tokens"
            ),
            "thinking_tokens": usage.get(
                "thinking_tokens"
            ),
            "total_tokens": usage.get(
                "total_tokens"
            ),
            "latency_ms": result.get(
                "latency_ms"
            ),
            "attempts": result.get(
                "attempts"
            ),
        }

        rows.append(row)

        print_json(row)

    summary = {
        "generation_runs": len(rows),

        "models": sorted({
            row["model"]
            for row in rows
        }),

        "input_tokens": summarize_metric(
            rows,
            "input_tokens",
        ),

        "output_tokens": summarize_metric(
            rows,
            "output_tokens",
        ),

        "thinking_tokens": summarize_metric(
            rows,
            "thinking_tokens",
        ),

        "total_tokens": summarize_metric(
            rows,
            "total_tokens",
        ),

        "latency_ms": summarize_metric(
            rows,
            "latency_ms",
        ),

        "attempts": summarize_metric(
            rows,
            "attempts",
        ),
    }

    print_section("EXPERIMENT SUMMARY")

    print_json(summary)

    output_path = save_experiment(
        experiment_name="token_usage_analysis",
        payload={
            "records": rows,
            "summary": summary,
        },
    )

    print(f"\n[OK] Saved: {output_path}")

    print("\n[OK] Analysis completed.")


if __name__ == "__main__":
    main()
