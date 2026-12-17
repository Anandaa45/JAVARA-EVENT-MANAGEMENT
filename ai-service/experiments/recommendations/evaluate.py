import argparse
from collections import defaultdict
from .rank_products import MODEL_B_PATH, fit_catalog_ranker
from .validate_dataset import EXPECTED_SPLITS, index_by_id, read_rows


K = 3


def print_scores(label: str, hits: list[tuple[int, int]]) -> None:
    slots = K * len(hits)
    total_a = sum(a for a, _ in hits)
    total_b = sum(b for _, b in hits)
    print(f"{label} (n={len(hits)})")
    print(f"  A (name): {total_a / slots:.4f} ({total_a}/{slots})")
    print(f"  B (name + description): {total_b / slots:.4f} ({total_b}/{slots})")


def evaluate(split: str, *, export_model: bool = False) -> None:
    splits = index_by_id(
        read_rows("event_splits.csv", {"event_id", "split"}),
        "event_id",
        "event_splits.csv",
    )
    event_ids = {event_id for event_id, row in splits.items() if row["split"] == split}
    expected_count = EXPECTED_SPLITS[split]
    if len(event_ids) != expected_count:
        raise ValueError(f"Expected {expected_count} {split} events, found {len(event_ids)}")

    events = index_by_id(
        read_rows("events.csv", {"id", "name", "description"}), "id", "events.csv"
    )
    relevant_ids: dict[str, set[str]] = defaultdict(set)
    for row in read_rows("relevance.csv", {"event_id", "product_id", "relevance"}):
        if row["event_id"] in event_ids and row["relevance"] == "1":
            relevant_ids[row["event_id"]].add(row["product_id"])

    ranker = fit_catalog_ranker()
    if export_model:
        ranker.save_model_b()
        print(f"Saved final configuration B to {MODEL_B_PATH}")

    hits_by_description: dict[bool, list[tuple[int, int]]] = {True: [], False: []}
    print(f"{split.capitalize() + ' event':<12} {'A':>5} {'B':>5}")
    for event_id in sorted(event_ids):
        event = events[event_id]
        relevant = relevant_ids[event_id]
        ranked_a = ranker.rank(event["name"])
        ranked_b = ranker.rank(event["name"], event["description"])
        hits_a = sum(result.product_id in relevant for result in ranked_a[:K])
        hits_b = sum(result.product_id in relevant for result in ranked_b[:K])
        has_description = bool(event["description"].strip())
        hits_by_description[has_description].append((hits_a, hits_b))
        print(f"{event_id:<12} {hits_a:>3}/{K} {hits_b:>3}/{K}")

    all_hits = hits_by_description[True] + hits_by_description[False]
    print_scores(f"Mean Precision@{K} on {split}", all_hits)
    if split == "test":
        for has_description, label in ((True, "With description"), (False, "Without description")):
            hits = hits_by_description[has_description]
            if hits:
                print_scores(label, hits)
        return

    total_a = sum(a for a, _ in all_hits)
    total_b = sum(b for _, b in all_hits)
    if total_b > total_a:
        print(f"Selected B: higher dev Precision@{K}.")
    elif total_a > total_b:
        print(f"Selected A: higher dev Precision@{K}.")
    else:
        print(f"Selected A: equal dev Precision@{K} with fewer input fields.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare A and B using Precision@3.")
    parser.add_argument("split", choices=EXPECTED_SPLITS)
    parser.add_argument("--export-model", action="store_true", help="Save final model B as JSON")
    args = parser.parse_args()
    evaluate(args.split, export_model=args.export_model)


if __name__ == "__main__":
    main()
