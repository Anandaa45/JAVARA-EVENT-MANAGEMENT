import re
from collections import Counter, defaultdict
from .evaluate import K
from .evaluate_category_roles_dev import ROLE_CUES, matching_values, rerank
from .evaluate_explicit_constraints_dev import detect_constraints, filter_candidates
from .evaluate_ingredient_fit_dev import apply_ingredient_constraints, fill_sweetener_slot
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows

GIFT_TYPE = r"\b(?:bingkisan|hampers?|paket hadiah)\b"
DRINK_ROLES = (
    (r"\bkopi\b", r"kopi", "Coffee, Tea & Beyond", {"kopi"}),
    (
        r"\b(?:minuman cokelat|cokelat (?:panas|dingin|minum)|es cokelat)\b",
        r"(?:(?:minuman |es )?cokelat)",
        "Coffee, Tea & Beyond",
        {"cokelat minum", "drinking chocolate"},
    ),
    (r"\b(?:sirup|larutan nira)\b", r"(?:sirup|larutan nira)", "Sweetener", {"sirup"}),
)

def requested_gift(text: str) -> bool:
    return bool(
        re.search(GIFT_TYPE, text)
        and not re.search(r"\b(?:tanpa|bukan)\s+(?:bingkisan|hampers?|paket hadiah)\b", text)
    )

def requested_drink_roles(text: str) -> list[tuple[str, set[str]]]:
    return [
        (category, role_tags)
        for cue, exclusion, category, role_tags in DRINK_ROLES
        if re.search(cue, text) and not re.search(rf"\btanpa\s+{exclusion}\b", text)
    ]

def rank_comparison(
    name: str,
    description: str | None,
    ranker: ProductRanker,
    catalog: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
) -> tuple[list[str], list[str], str | None]:
    text = build_event_text(name, description).casefold()
    candidates = ranker.rank_candidates(name, description)
    return apply_ranking_rules(text, candidates, catalog, tags)


def apply_ranking_rules(
    text: str,
    candidates: list[Recommendation],
    catalog: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
) -> tuple[list[str], list[str], str | None]:
    eligible = apply_ingredient_constraints(text, candidates, catalog, tags)
    eligible = filter_candidates(detect_constraints(text), eligible, catalog, tags)
    ingredient_roles = matching_values(text, ROLE_CUES)

    def rank_pool(pool: list[Recommendation]) -> list[str]:
        return rerank(pool, catalog, set(), ingredient_roles, 1.0, 1.5)

    top = rank_pool(eligible)
    baseline = fill_sweetener_slot(text, top, eligible, catalog, tags, prefer_fine_sugar=True)
    if requested_gift(text):
        rice_theme = bool(re.search(r"\bberas\b", text))
        gift_pool = [
            item
            for item in eligible
            if catalog[item.product_id]["category"] == "Hampers & Gifts"
            and (not rice_theme or "beras" in tags[item.product_id])
        ]
        return baseline, rank_pool(gift_pool), "gift type"

    drink_roles = requested_drink_roles(text)
    if len(drink_roles) < 2:
        return baseline, baseline, None

    selected = []
    for category, role_tags in drink_roles:
        pool = [
            item
            for item in eligible
            if item.product_id not in selected
            and catalog[item.product_id]["category"] == category
            and not role_tags.isdisjoint(tags[item.product_id])
        ]
        selected.extend(rank_pool(pool)[:1])
    remaining = [pid for pid in baseline if pid not in selected]
    return baseline, (selected + remaining)[:K], "drink roles"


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
    tags = {
        pid: {tag.strip().casefold() for tag in product["tags"].split(";")}
        for pid, product in products.items()
    }
    ranker = ProductRanker(products)
    baseline_hits = variant_hits = changed = 0
    activated: Counter[str] = Counter()
    print(f"B on {len(dev_ids)} dev events, {len(products)} products")
    for event_id, event in sorted(events.items()):
        before, after, mode = rank_comparison(
            event["name"], event["description"], ranker, products, tags
        )
        baseline_hits += len(relevant[event_id].intersection(before))
        variant_hits += len(relevant[event_id].intersection(after))
        changed += before != after
        if mode:
            activated[mode] += 1
            print(f"{event_id}: {mode} | {', '.join(before)} -> {', '.join(after)}")

    slots = len(dev_ids) * K
    print(f"Baseline B:            {baseline_hits / slots:.2%} ({baseline_hits}/{slots})")
    print(f"Product type + roles:  {variant_hits / slots:.2%} ({variant_hits}/{slots})")
    print(f"Rule activation: gift type={activated['gift type']}, drink roles={activated['drink roles']}")
    print(f"Events with a different top {K}: {changed}/{len(dev_ids)}")


if __name__ == "__main__":
    main()
