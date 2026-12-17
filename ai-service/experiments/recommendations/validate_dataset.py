import csv
from collections import Counter
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "recommendations"
EXPECTED_SPLITS = {"dev": 10, "test": 20}


def read_rows(filename: str, required_columns: set[str]) -> list[dict[str, str]]:
    with (DATA_DIR / filename).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        missing_columns = required_columns - set(reader.fieldnames or [])
        if missing_columns:
            raise ValueError(f"{filename}: missing columns {sorted(missing_columns)}")

        rows = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{filename}, line {reader.line_num}: wrong column count")
            rows.append(row)
        return rows


def index_by_id(
    rows: list[dict[str, str]], id_column: str, filename: str
) -> dict[str, dict[str, str]]:
    indexed = {}
    for row in rows:
        record_id = row[id_column]
        if not record_id or record_id != record_id.strip():
            raise ValueError(f"{filename}: invalid {id_column} {record_id!r}")
        if record_id in indexed:
            raise ValueError(f"{filename}: duplicate {id_column} {record_id!r}")
        indexed[record_id] = row
    return indexed


def build_event_text(name: str, description: str | None = None) -> str:
    name = name.strip()
    if not name:
        raise ValueError("Event name is required")
    description = (description or "").strip()
    return f"{name} {description}" if description else name


def main() -> None:
    events = index_by_id(
        read_rows("events.csv", {"id", "name", "description"}), "id", "events.csv"
    )
    products = index_by_id(
        read_rows("products.csv", {"product_id"}), "product_id", "products.csv"
    )
    splits = index_by_id(
        read_rows("event_splits.csv", {"event_id", "split"}),
        "event_id",
        "event_splits.csv",
    )
    if splits.keys() != events.keys():
        missing = sorted(events.keys() - splits.keys())
        unknown = sorted(splits.keys() - events.keys())
        raise ValueError(f"event_splits.csv: missing event IDs {missing}, unknown IDs {unknown}")

    split_counts = Counter(row["split"] for row in splits.values())
    if split_counts != EXPECTED_SPLITS:
        raise ValueError(f"event_splits.csv: expected {EXPECTED_SPLITS}, got {dict(split_counts)}")

    pairs = set()
    labeled_events = set()
    for row in read_rows("relevance.csv", {"event_id", "product_id", "relevance"}):
        event_id, product_id = row["event_id"], row["product_id"]
        pair = (event_id, product_id)
        if event_id not in events or product_id not in products:
            raise ValueError(f"relevance.csv: unknown event or product ID in {pair}")
        if pair in pairs:
            raise ValueError(f"relevance.csv: duplicate pair {pair}")
        if row["relevance"] != "1":
            raise ValueError(f"relevance.csv: expected label 1 for {pair}, got {row['relevance']!r}")
        pairs.add(pair)
        labeled_events.add(event_id)

    name_only_counts = Counter()
    for event_id, event in events.items():
        try:
            text = build_event_text(event["name"], event["description"])
        except ValueError as error:
            raise ValueError(f"events.csv, event {event_id}: {error}") from error
        if text == event["name"].strip():
            name_only_counts[splits[event_id]["split"]] += 1

    print(f"OK: {len(events)} unique event IDs and {len(products)} unique product IDs.")
    print(f"OK: one split per event ({split_counts['dev']} dev, {split_counts['test']} test).")
    print(f"OK: {len(pairs)} unique pairs with label 1 across {len(labeled_events)} events.")
    print(
        f"OK: prepared text for all {len(events)} events, "
        f"including {sum(name_only_counts.values())} using name only "
        f"({name_only_counts['dev']} dev, {name_only_counts['test']} test)."
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as error:
        raise SystemExit(f"FAILED: {error}") from error
