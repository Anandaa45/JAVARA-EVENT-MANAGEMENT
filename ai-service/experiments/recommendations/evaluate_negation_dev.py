import re
from collections import defaultdict
from .evaluate import K
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, term_counts
from .validate_dataset import EXPECTED_SPLITS, index_by_id, read_rows

NO_SEASONING = re.compile(
    r"\btanpa\s+(?:tambahan\s+)?(?:bumbu|rempah)(?:\s+dan\s+(?:bumbu|rempah))?"
    r"(?=\s*(?:[.,!?;:]|$)|\s+(?:untuk|agar|supaya|sehingga|saat|ketika)\b)",
    re.IGNORECASE,
)
SEASONING_CATEGORIES = {"Spice, Herb & Seasoning", "Sauce & Condiments", "Salt"}
SEASONING_TAGS = {"bumbu", "rempah", "garam", "seasoning", "spice", "spices", "salt"}

def remove_seasoning_constraint(
    name: str, description: str | None
) -> tuple[str, str | None, bool]:
    name, name_matches = NO_SEASONING.subn(" ", name)
    description_matches = 0
    if description is not None:
        description, description_matches = NO_SEASONING.subn(" ", description)
    return name, description, bool(name_matches or description_matches)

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
    seasoning_ids = {
        product_id
        for product_id, product in products.items()
        if product["category"] in SEASONING_CATEGORIES
        or not SEASONING_TAGS.isdisjoint(term_counts(product["tags"]))
    }
    ranker = ProductRanker(products)

    print(f"B on {len(dev_ids)} dev events, {len(products)} products")
    print(f"{'Event':<10} {'Baseline':>8} {'Negation':>8} {'Rule applied':>12}")
    baseline_hits = negation_hits = applied_count = 0
    for event_id in sorted(dev_ids):
        event = events[event_id]
        name, description = event["name"], event["description"]
        before = ranker.rank(name, description)
        positive_name, positive_description, applied = remove_seasoning_constraint(
            name, description
        )
        if applied:
            if not positive_name.strip():
                positive_name, positive_description = positive_description or "", None
            after = (
                ranker.rank(
                    positive_name,
                    positive_description,
                    excluded_product_ids=seasoning_ids,
                )
                if positive_name.strip()
                else []
            )
            applied_count += 1
        else:
            after = before

        before_hits = sum(item.product_id in relevant[event_id] for item in before[:K])
        after_hits = sum(item.product_id in relevant[event_id] for item in after[:K])
        baseline_hits += before_hits
        negation_hits += after_hits
        print(f"{event_id:<10} {before_hits:>6}/{K} {after_hits:>6}/{K} {'yes' if applied else 'no':>12}")
        if applied:
            print(f"  baseline: {', '.join(item.product_id for item in before)}")
            print(f"  negation: {', '.join(item.product_id for item in after)}")

    slots = len(dev_ids) * K
    print(f"Rule applied to {applied_count}/{len(dev_ids)} dev events.")
    print(f"Baseline B Precision@{K}: {baseline_hits / slots:.2%} ({baseline_hits}/{slots})")
    print(f"Negation B Precision@{K}: {negation_hits / slots:.2%} ({negation_hits}/{slots})")


if __name__ == "__main__":
    main()
