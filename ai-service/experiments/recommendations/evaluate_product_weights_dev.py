from collections import defaultdict

from .evaluate import K
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker
from .validate_dataset import EXPECTED_SPLITS, index_by_id, read_rows


VARIANTS = (
    ("Baseline", {}),
    *((f"{field} x2", {field: 2}) for field in PRODUCT_TEXT_FIELDS),
    *(
        (f"{field} x0.5", {other: 2 for other in PRODUCT_TEXT_FIELDS if other != field})
        for field in PRODUCT_TEXT_FIELDS
    ),
    ("name + tags x2", {"name": 2, "tags": 2}),
)


def weighted_catalog(
    products: dict[str, dict[str, str]], weights: dict[str, int]
) -> dict[str, dict[str, str]]:
    return {
        product_id: {
            field: " ".join([product[field]] * weights.get(field, 1))
            for field in PRODUCT_TEXT_FIELDS
        }
        for product_id, product in products.items()
    }


def main() -> None:
    dev_ids = {
        row["event_id"]
        for row in read_rows("event_splits.csv", {"event_id", "split"})
        if row["split"] == "dev"
    }
    if len(dev_ids) != EXPECTED_SPLITS["dev"]:
        raise ValueError(f"Expected {EXPECTED_SPLITS['dev']} dev events, found {len(dev_ids)}")

    events = index_by_id(
        [
            row
            for row in read_rows("events.csv", {"id", "name", "description"})
            if row["id"] in dev_ids
        ],
        "id",
        "events.csv",
    )
    relevant: dict[str, set[str]] = defaultdict(set)
    for row in read_rows("relevance.csv", {"event_id", "product_id", "relevance"}):
        if row["event_id"] in dev_ids and row["relevance"] == "1":
            relevant[row["event_id"]].add(row["product_id"])

    products = index_by_id(
        read_rows("products.csv", {"product_id", *PRODUCT_TEXT_FIELDS}),
        "product_id",
        "products.csv",
    )
    print(f"B on {len(dev_ids)} dev events, {len(products)} products")
    slots = len(dev_ids) * K
    hits_by_variant: dict[str, dict[str, int]] = {}
    for variant, weights in VARIANTS:
        ranker = ProductRanker(weighted_catalog(products, weights))
        hits_by_variant[variant] = {
            event_id: sum(
                result.product_id in relevant[event_id]
                for result in ranker.rank(event["name"], event["description"])[:K]
            )
            for event_id, event in sorted(events.items())
        }
        hits = sum(hits_by_variant[variant].values())
        print(f"{variant:<18} {hits / slots:>6.2%} ({hits}/{slots})")

    baseline = hits_by_variant["Baseline"]
    best_total = max(sum(hits.values()) for hits in hits_by_variant.values())
    best_variants = [
        variant for variant, hits in hits_by_variant.items() if sum(hits.values()) == best_total
    ]
    print(f"Best dev score: {', '.join(best_variants)} ({best_total / slots:.2%})")
    for variant in best_variants:
        for event_id, hits in hits_by_variant[variant].items():
            if hits != baseline[event_id]:
                print(f"  {variant}, {event_id}: {baseline[event_id]}/{K} -> {hits}/{K}")


if __name__ == "__main__":
    main()
