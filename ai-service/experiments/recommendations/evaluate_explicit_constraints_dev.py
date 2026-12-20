import re
from collections import Counter, defaultdict
from .evaluate import K
from .evaluate_category_roles_dev import ROLE_CUES, matching_values, rerank
from .evaluate_ingredient_fit_dev import apply_ingredient_constraints, fill_sweetener_slot
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows

NO_SOY = "no soy"
NO_MOULDED_SUGAR = "no moulded sugar"
LIQUID_SWEETENER = "liquid sweetener"
NEGATED_INGREDIENT = r"(?:tidak (?:boleh|dipakai|digunakan)|dilarang)"
MOULDED_SUGAR = r"gula\s+(?:(?:aren|kelapa)\s+)?cetak"
RULES = {
    NO_SOY: re.compile(
        r"\b(?:tanpa\s+(?:(?:memakai|menggunakan|menambahkan)\s+)?"
        r"(?:(?:kecap|saus)\s+)?(?:berbahan\s+)?kedelai"
        r"|bebas\s+(?:dari\s+)?kedelai"
        rf"|kedelai\s+{NEGATED_INGREDIENT})\b",
        re.IGNORECASE,
    ),
    NO_MOULDED_SUGAR: re.compile(
        rf"\b(?:tanpa\s+(?:(?:memakai|menggunakan|menambahkan)\s+)?{MOULDED_SUGAR}"
        rf"|{MOULDED_SUGAR}(?:\s+dan\s+gula\s+batu)?\s+{NEGATED_INGREDIENT})\b",
        re.IGNORECASE,
    ),
    LIQUID_SWEETENER: re.compile(
        r"\b(?:pemanis\s+(?:harus|wajib)\s+(?:dalam\s+bentuk\s+)?cair"
        r"|hanya\s+(?:(?:memakai|menggunakan)\s+)?pemanis\s+"
        r"(?:(?:yang\s+)?(?:sudah\s+)?dalam\s+bentuk\s+)?cair"
        r"|larutan\s+nira\s+cair)\b(?!\s+atau\b)",
        re.IGNORECASE,
    ),
}

def detect_constraints(text: str) -> set[str]:
    return {name for name, pattern in RULES.items() if pattern.search(text)}

def filter_candidates(
    active: set[str],
    candidates: list[Recommendation],
    catalog: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
) -> list[Recommendation]:
    filtered = []
    for item in candidates:
        pid = item.product_id
        product_tags = tags[pid]
        if NO_SOY in active and "kedelai" in product_tags:
            continue
        if NO_MOULDED_SUGAR in active and "gula cetak" in product_tags:
            continue
        if (
            LIQUID_SWEETENER in active
            and catalog[pid]["category"] == "Sweetener"
            and "sirup" not in product_tags
        ):
            continue
        filtered.append(item)
    return filtered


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
    activated: Counter[str] = Counter()
    totals = {"Baseline": 0, "Explicit constraints": 0}
    changed = 0
    print(f"B on {len(dev_ids)} dev events, {len(products)} products")
    for event_id, event in sorted(events.items()):
        args = event["name"], event["description"]
        text = build_event_text(*args).casefold()
        roles = matching_values(text, ROLE_CUES)
        eligible = apply_ingredient_constraints(text, ranker.rank_candidates(*args), products, tags)
        before = rerank(eligible, products, set(), roles, 1.0, 1.5)
        before = fill_sweetener_slot(text, before, eligible, products, tags, prefer_fine_sugar=True)

        active = detect_constraints(text)
        activated.update(active)
        filtered = filter_candidates(active, eligible, products, tags)
        after = rerank(filtered, products, set(), roles, 1.0, 1.5)
        after = fill_sweetener_slot(text, after, filtered, products, tags, prefer_fine_sugar=True)

        totals["Baseline"] += len(relevant[event_id].intersection(before))
        totals["Explicit constraints"] += len(relevant[event_id].intersection(after))
        changed += before != after
        if active:
            print(f"{event_id}: {', '.join(sorted(active))}; removed {len(eligible) - len(filtered)} candidates")
            print(f"  before: {', '.join(before)}")
            print(f"  after:  {', '.join(after)}")

    slots = len(dev_ids) * K
    for variant, hits in totals.items():
        print(f"{variant:<22} {hits / slots:>6.2%} ({hits}/{slots})")
    print("Rule activation:", ", ".join(f"{rule}={activated[rule]}" for rule in RULES))
    print(f"Events with a different top {K}: {changed}/{len(dev_ids)}")


if __name__ == "__main__":
    main()
