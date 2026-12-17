from collections import defaultdict
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker
from .validate_dataset import EXPECTED_SPLITS, index_by_id, read_rows
K = 3

def main() -> None:
    splits = index_by_id(
        read_rows("event_splits.csv", {"event_id", "split"}),
        "event_id",
        "event_splits.csv",
    )
    dev_ids = {event_id for event_id, row in splits.items() if row["split"] == "dev"}
    if len(dev_ids) != EXPECTED_SPLITS["dev"]:
        raise ValueError(f"Expected {EXPECTED_SPLITS['dev']} dev events, found {len(dev_ids)}")

    events = index_by_id(
        read_rows("events.csv", {"id", "name", "description"}), "id", "events.csv"
    )
    products = index_by_id(
        read_rows("products.csv", {"product_id", *PRODUCT_TEXT_FIELDS}),
        "product_id",
        "products.csv",
    )
    relevant_ids: dict[str, set[str]] = defaultdict(set)
    for row in read_rows("relevance.csv", {"event_id", "product_id", "relevance"}):
        if row["event_id"] in dev_ids and row["relevance"] == "1":
            relevant_ids[row["event_id"]].add(row["product_id"])

    ranker = ProductRanker(products)
    total_a = total_b = 0
    print(f"{'Dev event':<12} {'A':>5} {'B':>5}")
    for event_id in sorted(dev_ids):
        event = events[event_id]
        relevant = relevant_ids[event_id]
        ranked_a = ranker.rank(event["name"])
        ranked_b = ranker.rank(event["name"], event["description"])
        hits_a = sum(result.product_id in relevant for result in ranked_a[:K])
        hits_b = sum(result.product_id in relevant for result in ranked_b[:K])
        total_a += hits_a
        total_b += hits_b
        print(f"{event_id:<12} {hits_a:>3}/{K} {hits_b:>3}/{K}")

    total_slots = K * len(dev_ids)
    print(f"Mean Precision@{K} A (name): {total_a / total_slots:.4f} ({total_a}/{total_slots})")
    print(
        f"Mean Precision@{K} B (name + description): "
        f"{total_b / total_slots:.4f} ({total_b}/{total_slots})"
    )
    if total_b > total_a:
        print(f"Selected B: higher dev Precision@{K}.")
    elif total_a > total_b:
        print(f"Selected A: higher dev Precision@{K}.")
    else:
        print(f"Selected A: equal dev Precision@{K} with fewer input fields.")


if __name__ == "__main__":
    main()
