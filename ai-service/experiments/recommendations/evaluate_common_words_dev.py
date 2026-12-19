from collections import defaultdict

from .evaluate import K
from .evaluate_category_roles_dev import ROLE_CUES, matching_values, rerank
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows


FUNCTION_WORDS = {
    "atau", "dan", "dari", "dalam", "dengan", "lalu", "pada", "saat", "untuk", "yang",
}
GENERAL_CONTEXT = {"aroma", "bahan", "dapur", "jenis", "tiga"}
MULTIPLIER = 0.25
VARIANTS = (
    ("Baseline", set()),
    ("Function words", FUNCTION_WORDS),
    ("General context", GENERAL_CONTEXT),
    ("Both groups", FUNCTION_WORDS | GENERAL_CONTEXT),
)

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

    catalog = index_by_id(
        read_rows("products.csv", {"product_id", *PRODUCT_TEXT_FIELDS}),
        "product_id",
        "products.csv",
    )
    products = enrich_usage_tags(catalog)
    ranker = ProductRanker(products)
    hits_by_variant: dict[str, dict[str, int]] = {}
    rankings: dict[str, dict[str, list[str]]] = {}
    for variant, terms in VARIANTS:
        multipliers = dict.fromkeys(terms, MULTIPLIER)
        hits_by_variant[variant] = {}
        rankings[variant] = {}
        for event_id, event in sorted(events.items()):
            args = event["name"], event["description"]
            roles = matching_values(build_event_text(*args).casefold(), ROLE_CUES)
            candidates = ranker.rank_candidates(*args, query_term_multipliers=multipliers)
            top_ids = rerank(
                candidates, products, set(), roles, category_boost=1.0, role_boost=1.5
            )
            rankings[variant][event_id] = top_ids
            hits_by_variant[variant][event_id] = len(relevant[event_id].intersection(top_ids))

    slots = len(dev_ids) * K
    print(f"B on {len(dev_ids)} dev events, {len(products)} products")
    baseline = hits_by_variant["Baseline"]
    for variant, hits_by_event in hits_by_variant.items():
        hits = sum(hits_by_event.values())
        zeros = sum(score == 0 for score in hits_by_event.values())
        print(f"{variant:<17} {hits / slots:>6.2%} ({hits}/{slots}), 0/{K}: {zeros}")
        for event_id, score in hits_by_event.items():
            if rankings[variant][event_id] != rankings["Baseline"][event_id]:
                print(f"  {event_id}: {baseline[event_id]}/{K} -> {score}/{K}")
                print(f"  before: {', '.join(rankings['Baseline'][event_id])}")
                print(f"  after:  {', '.join(rankings[variant][event_id])}")


if __name__ == "__main__":
    main()
