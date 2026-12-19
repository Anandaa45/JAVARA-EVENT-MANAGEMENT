import re
from collections import defaultdict
from .evaluate import K
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows

CATEGORY_CUES = (
    (r"\b(?:nasi|tumpeng)\b", {"Rice, Grains & Beans"}),
    (r"\b(?:kudapan|biskuit)\b", {"Flour & Baking Ingredients"}),
    (r"\bbumbu dapur\b", {"Spice, Herb & Seasoning"}),
    (r"\bsambal\b", {"Sauce & Condiments"}),
)
ROLE_CUES = (
    (r"\b(?:tumpeng|nasi kuning|beras pulen)\b", {"beras putih", "nasi kuning"}),
    (r"\bkudapan kukus\b", {"kudapan kukus", "sticky rice"}),
    (r"\bketan (?:hitam|gelap)\b", {"ketan hitam"}),
    (r"\bbubur kacang\b", {"kacang hijau"}),
    (r"\bbiskuit\b.*\b(?:umbi|singkong)\b", {"tepung singkong", "mocaf"}),
    (r"\bminyak nabati\b", {"minyak kelapa"}),
    (r"\bbumbu dapur\b", {"bumbu", "rempah"}),
    (r"\bbatang aromatik\b", {"batang aromatik", "serai"}),
    (r"\b(?:nira cair|larutan nira)\b", {"sirup"}),
)
VARIANTS = (
    ("Usage tags", 1.0, 1.0),
    ("Category", 1.25, 1.0),
    ("Role", 1.0, 1.5),
    ("Category + role", 1.25, 1.5),
)

def matching_values(text: str, cues: tuple[tuple[str, set[str]], ...]) -> set[str]:
    return {value for pattern, values in cues if re.search(pattern, text) for value in values}

def rerank(
    candidates: list[Recommendation],
    products: dict[str, dict[str, str]],
    categories: set[str],
    roles: set[str],
    category_boost: float,
    role_boost: float,
) -> list[str]:
    adjusted = {}
    for item in candidates:
        product = products[item.product_id]
        tags = {tag.strip().casefold() for tag in product["tags"].split(";")}
        score = item.score
        if product["category"] in categories:
            score *= category_boost
        if not roles.isdisjoint(tags):
            score *= role_boost
        adjusted[item.product_id] = score
    return sorted(adjusted, key=lambda product_id: (-adjusted[product_id], product_id))[:K]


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
    hits_by_variant: dict[str, dict[str, int]] = {name: {} for name, _, _ in VARIANTS}
    rankings: dict[str, dict[str, list[str]]] = {}
    for event_id, event in sorted(events.items()):
        args = event["name"], event["description"]
        candidates = ranker.rank_candidates(*args)
        text = build_event_text(*args).casefold()
        categories = matching_values(text, CATEGORY_CUES)
        roles = matching_values(text, ROLE_CUES)
        rankings[event_id] = {}
        for variant, category_boost, role_boost in VARIANTS:
            top_ids = rerank(candidates, products, categories, roles, category_boost, role_boost)
            rankings[event_id][variant] = top_ids
            hits_by_variant[variant][event_id] = len(set(top_ids) & relevant[event_id])

    slots = len(dev_ids) * K
    print(f"B on {len(dev_ids)} dev events, {len(products)} products")
    baseline = hits_by_variant["Usage tags"]
    for variant, scores in hits_by_variant.items():
        hits = sum(scores.values())
        zeros = sum(score == 0 for score in scores.values())
        print(f"{variant:<17} {hits / slots:>6.2%} ({hits}/{slots}), 0/{K}: {zeros}")
        for event_id, score in scores.items():
            if score != baseline[event_id]:
                print(f"  {event_id}: {baseline[event_id]}/{K} -> {score}/{K}")
                print(f"  before: {', '.join(rankings[event_id]['Usage tags'])}")
                print(f"  after:  {', '.join(rankings[event_id][variant])}")


if __name__ == "__main__":
    main()
