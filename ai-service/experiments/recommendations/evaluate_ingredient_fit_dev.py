import re
from collections import defaultdict

from .evaluate import K
from .evaluate_category_roles_dev import ROLE_CUES, matching_values, rerank
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows


DARK_STICKY_RICE = re.compile(r"\bketan (?:hitam|gelap)\b")
WHITE_STICKY_RICE = re.compile(r"\bketan putih\b")
GIFT_REQUEST = re.compile(r"\b(?:hamper|hampers|bingkisan|paket hadiah)\b")
PALM_SUGAR_TAGS = {"gula aren", "gula kelapa"}


def apply_ingredient_constraints(
    text: str,
    candidates: list[Recommendation],
    products: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
) -> list[Recommendation]:
    dark = bool(DARK_STICKY_RICE.search(text))
    white = bool(WHITE_STICKY_RICE.search(text))
    conflicting_color = {"ketan putih"} if dark and not white else set()
    if white and not dark:
        conflicting_color = {"ketan hitam"}
        
    standalone_ingredients = (
        re.search(r"\bbiskuit\b", text)
        and re.search(r"\b(?:adonan|minyak|tepung)\b", text)
        and not GIFT_REQUEST.search(text)
    )
    return [
        item
        for item in candidates
        if conflicting_color.isdisjoint(tags[item.product_id])
        and not (standalone_ingredients and products[item.product_id]["category"] == "Hampers & Gifts")
    ]


def fill_sweetener_slot(
    text: str,
    top: list[str],
    candidates: list[Recommendation],
    products: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
    *,
    prefer_fine_sugar: bool = False,
) -> list[str]:
    if re.search(r"\bbubur\b", text) and re.search(r"\bnira\b", text):
        required_tag = "sirup"
    elif (
        re.search(r"\bbiskuit\b", text)
        and re.search(r"\bgula\b", text)
        and re.search(r"\bkaramel\b", text)
    ):
        required_tag = "karamel"
    else:
        return top

    sweeteners = [
        item.product_id
        for item in candidates
        if products[item.product_id]["category"] == "Sweetener"
        and required_tag in tags[item.product_id]
        and not PALM_SUGAR_TAGS.isdisjoint(tags[item.product_id])
    ]
    if not sweeteners:
        return top

    preferred = sweeteners
    if prefer_fine_sugar and required_tag == "karamel" and re.search(r"\badonan\b", text):
        preferred = [pid for pid in sweeteners if "kristal halus" in tags[pid]] or sweeteners
    if any(product_id in preferred for product_id in top):
        return top

    existing = next((pid for pid in top if pid in sweeteners), None)
    if existing is not None:
        return [preferred[0] if pid == existing else pid for pid in top]
    return [*top[: K - 1], preferred[0]]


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
    scores: dict[str, list[int]] = {
        "Baseline": [],
        "Ingredient constraints": [],
        "Constraints + sweetener": [],
        "Fine sugar preference": [],
    }
    print(f"B on {len(dev_ids)} dev events, {len(products)} products")
    for event_id, event in sorted(events.items()):
        args = event["name"], event["description"]
        text = build_event_text(*args).casefold()
        roles = matching_values(text, ROLE_CUES)
        candidates = ranker.rank_candidates(*args)
        before = rerank(candidates, products, set(), roles, category_boost=1.0, role_boost=1.5)
        eligible = apply_ingredient_constraints(text, candidates, products, tags)
        filtered = rerank(eligible, products, set(), roles, category_boost=1.0, role_boost=1.5)
        covered = fill_sweetener_slot(text, filtered, eligible, products, tags)
        fine_sugar = fill_sweetener_slot(
            text, filtered, eligible, products, tags, prefer_fine_sugar=True
        )

        variants = (
            ("Baseline", before),
            ("Ingredient constraints", filtered),
            ("Constraints + sweetener", covered),
            ("Fine sugar preference", fine_sugar),
        )
        for name, top in variants:
            scores[name].append(len(relevant[event_id].intersection(top)))
        if any(top != before for _, top in variants[1:]):
            print(event_id)
            for name, top in variants:
                print(f"  {name}: {scores[name][-1]}/{K} | {', '.join(top)}")

    slots = len(dev_ids) * K
    for name, hits_by_event in scores.items():
        hits = sum(hits_by_event)
        zeros = sum(score == 0 for score in hits_by_event)
        print(f"{name:<24} {hits / slots:>6.2%} ({hits}/{slots}), 0/{K}: {zeros}")


if __name__ == "__main__":
    main()
