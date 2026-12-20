import re
from collections import Counter, defaultdict

from .evaluate import K
from .evaluate_category_roles_dev import ROLE_CUES, matching_values, rerank
from .evaluate_explicit_constraints_dev import detect_constraints, filter_candidates
from .evaluate_ingredient_fit_dev import apply_ingredient_constraints
from .evaluate_product_intent_dev import GIFT_TYPE, apply_ranking_rules
from .evaluate_role_coverage_dev import add_role_coverage, requested_roles
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows


REQUIRED_RICE = re.compile(
    r"\b(?:wajib|harus)\s+(?:bertema|berisi|mengandung|termasuk)\s+beras\b"
)
RICE_THEME = re.compile(
    rf"(?:{GIFT_TYPE}\s+(?:(?:khusus|berisi)\s+)?beras\b"
    r"|\b(?:bertema|tema(?:nya)?\s*(?::|adalah)?)\s+beras\b"
    r"|\bkhusus\s+beras\b)"
)
OPEN_THEME = re.compile(r"\b(?:tema(?:nya)?\s+(?:bebas|fleksibel)|bebas tema|tanpa tema khusus)\b")
EXAMPLES = re.compile(r"\b(?:misalnya|contohnya|seperti|antara lain|(?<!wajib )(?<!harus )termasuk)\b")
RICE_OPTIONAL = re.compile(
    r"\b(?:beras(?:,\s*\w+)*,?\s+atau|atau\s+beras|beras\s+(?:sebagai contoh|opsional|boleh))\b"
)
NEGATED_THEME = re.compile(r"\b(?:tanpa|bukan|tidak)(?:\s+(?:harus|wajib))?\s*$")


def gift_requires_rice(name: str, description: str | None) -> bool:
    clauses = re.split(r"[.;!?\n]", f"{name}\n{description or ''}".casefold())
    named_theme = False
    for clause in clauses:
        stated = EXAMPLES.split(clause, maxsplit=1)[0]
        if RICE_OPTIONAL.search(stated):
            continue
        if any(not NEGATED_THEME.search(stated[:match.start()]) for match in REQUIRED_RICE.finditer(stated)):
            return True
        named_theme |= any(
            not NEGATED_THEME.search(stated[:match.start()]) for match in RICE_THEME.finditer(stated)
        )
    return named_theme and not any(OPEN_THEME.search(clause) for clause in clauses)


def rank_gifts(
    candidates: list[Recommendation],
    products: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
    text: str,
    requires_rice: bool,
) -> list[str]:
    pool = [
        item for item in candidates
        if products[item.product_id]["category"] == "Hampers & Gifts"
        and (not requires_rice or "beras" in tags[item.product_id])
    ]
    return rerank(pool, products, set(), matching_values(text, ROLE_CUES), 1.0, 1.5)


def main() -> None:
    dev_ids = {
        row["event_id"]
        for row in read_rows("event_splits.csv", {"event_id", "split"})
        if row["split"] == "dev"
    }
    events = index_by_id(
        [row for row in read_rows("events.csv", {"id", "name", "description"}) if row["id"] in dev_ids],
        "id",
        "events.csv",
    )
    if len(dev_ids) != EXPECTED_SPLITS["dev"] or events.keys() != dev_ids:
        raise ValueError("Expected the full dev split")

    relevant: dict[str, set[str]] = defaultdict(set)
    for row in read_rows("relevance.csv", {"event_id", "product_id", "relevance"}):
        if row["event_id"] in dev_ids and row["relevance"] == "1":
            relevant[row["event_id"]].add(row["product_id"])
    catalog = index_by_id(
        read_rows("products.csv", {"product_id", *PRODUCT_TEXT_FIELDS}), "product_id", "products.csv"
    )
    products = enrich_usage_tags(catalog)
    tags = {
        pid: {tag.strip().casefold() for tag in product["tags"].split(";") if tag.strip()}
        for pid, product in products.items()
    }
    ranker = ProductRanker(products)
    counters: Counter[str] = Counter()
    print(f"TF-IDF B on {len(events)} dev events, {len(products)} products")
    for event_id, event in sorted(events.items()):
        name, description = event["name"], event["description"]
        text = build_event_text(name, description).casefold()
        candidates = ranker.rank_candidates(name, description)
        _, base, mode = apply_ranking_rules(text, candidates, products, tags)
        eligible = apply_ingredient_constraints(text, candidates, products, tags)
        eligible = filter_candidates(detect_constraints(text), eligible, products, tags)
        roles = requested_roles(name, description) if mode != "gift type" else []
        baseline, _, _ = add_role_coverage(base, roles, eligible, products, tags, text)

        variant = baseline
        if mode == "gift type":
            counters["gifts"] += 1
            variant = rank_gifts(eligible, products, tags, text, gift_requires_rice(name, description))

        baseline_hits = len(relevant[event_id].intersection(baseline))
        variant_hits = len(relevant[event_id].intersection(variant))
        counters.update(baseline=baseline_hits, variant=variant_hits, changed=int(baseline != variant))
        print(f"{event_id}: {baseline_hits}/{K} -> {variant_hits}/{K}")
        if baseline != variant:
            print("  Before:", ", ".join(products[pid]["name"] for pid in baseline))
            print("  After: ", ", ".join(products[pid]["name"] for pid in variant))

    slots = len(events) * K
    for key, label in (("baseline", "Ingredient role coverage"), ("variant", "Explicit gift theme")):
        hits = counters[key]
        print(f"{label}: {hits / slots:.2%} ({hits}/{slots})")
    print(f"Gift events: {counters['gifts']}/{len(events)} | top {K} changed: {counters['changed']}/{len(events)}")


if __name__ == "__main__":
    main()
