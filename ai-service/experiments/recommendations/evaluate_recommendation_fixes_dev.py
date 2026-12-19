import re
from collections import Counter, defaultdict

from .evaluate import K
from .evaluate_explicit_constraints_dev import detect_constraints, filter_candidates
from .evaluate_gift_theme_dev import gift_requires_rice, rank_gifts
from .evaluate_ingredient_fit_dev import apply_ingredient_constraints
from .evaluate_product_intent_dev import apply_ranking_rules
from .evaluate_role_coverage_dev import IngredientRole, add_role_coverage, requested_roles
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows


RICE_MIX = r"beras\s+campur(?:an)?|campuran\s+beras"
SINGLE_RICE = (
    r"beras(?:\s+(?:merah muda|merah|hitam|putih|cokelat|ungu))?"
    r"\s+(?:dari\s+)?(?:satu\s+varietas|varietas\s+tunggal)"
)
NO_RICE_MIX = re.compile(
    rf"\b(?:(?:tanpa|hindari|jangan\s+(?:pakai|gunakan))\s+(?:{RICE_MIX})"
    rf"|(?:{RICE_MIX})\s+(?:tidak\s+(?:boleh|dipakai|digunakan)|dilarang|dikecualikan))\b"
)
REQUIRED_SINGLE_RICE = re.compile(
    rf"\b(?:gunakan|pakai|pilih|wajib(?:\s+pakai)?|harus(?:\s+pakai)?)\s+{SINGLE_RICE}\b"
    rf"|^\s*{SINGLE_RICE}\b"
)
OPTIONAL_SINGLE_RICE = re.compile(
    rf"\b(?:tidak\s+(?:harus|wajib|perlu)|bukan)\s+(?:pakai\s+)?{SINGLE_RICE}\b"
)
CHILI_OIL = IngredientRole(r"minyak cabai", "Sauce & Condiments", "minyak cabai")
NEGATED_CHILI_OIL = re.compile(
    r"\b(?:(?:tanpa|bukan|jangan|hindari)\s+(?:(?:pakai|memakai|menggunakan)\s+)?minyak cabai"
    r"|minyak cabai\s+(?:dilarang|dikecualikan|tidak\s+(?:boleh|dipakai|digunakan)))\b"
)


def rank_with_fixes(
    name: str,
    description: str | None,
    candidates: list[Recommendation],
    products: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
) -> tuple[list[str], list[str], list[str], list[str]]:
    """Return the locked baseline, each fix in isolation, and all three fixes combined."""
    event_text = build_event_text(name, description).casefold()
    active = detect_constraints(event_text)
    eligible = apply_ingredient_constraints(event_text, candidates, products, tags)
    eligible = filter_candidates(active, eligible, products, tags)
    _, base, mode = apply_ranking_rules(event_text, candidates, products, tags)
    roles = requested_roles(name, description) if mode != "gift type" else []
    baseline, _, _ = add_role_coverage(base, roles, eligible, products, tags, event_text)

    if mode == "gift type":
        gifts = rank_gifts(eligible, products, tags, event_text, gift_requires_rice(name, description))
        return baseline, baseline, baseline, gifts

    covered_roles = roles
    if re.search(rf"\b{CHILI_OIL.cue}\b", event_text) and not NEGATED_CHILI_OIL.search(event_text):
        covered_roles = [*roles, CHILI_OIL]
    with_chili_oil, _, _ = add_role_coverage(base, covered_roles, eligible, products, tags, event_text)

    # Preserve the existing reranking after filtering blended rice from the candidate pool.
    single_rice = any(
        REQUIRED_SINGLE_RICE.search(field) and not OPTIONAL_SINGLE_RICE.search(field)
        for field in (name.casefold(), (description or "").casefold())
    )
    if not (NO_RICE_MIX.search(event_text) or single_rice):
        return baseline, with_chili_oil, baseline, with_chili_oil
    candidates = [item for item in candidates if "beras campur" not in tags[item.product_id]]
    eligible = [item for item in eligible if "beras campur" not in tags[item.product_id]]
    _, rice_top, _ = apply_ranking_rules(event_text, candidates, products, tags)
    with_rice, _, _ = add_role_coverage(rice_top, roles, eligible, products, tags, event_text)
    combined, _, _ = add_role_coverage(rice_top, covered_roles, eligible, products, tags, event_text)
    return baseline, with_chili_oil, with_rice, combined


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
    variants = ("Locked baseline", "Chili oil coverage", "No mixed rice", "All three fixes")
    totals: Counter[str] = Counter()
    changed: Counter[str] = Counter()
    print(f"TF-IDF B on {len(events)} dev events, {len(products)} products")
    for event_id, event in sorted(events.items()):
        name, description = event["name"], event["description"]
        results = rank_with_fixes(name, description, ranker.rank_candidates(name, description), products, tags)
        scores = []
        for variant, top in zip(variants, results):
            hits = len(relevant[event_id].intersection(top))
            totals[variant] += hits
            changed[variant] += top != results[0]
            scores.append(f"{hits}/{K}")
        print(f"{event_id}: {' | '.join(scores)}")
    slots = len(events) * K
    for variant in variants:
        hits = totals[variant]
        print(f"{variant}: {hits / slots:.2%} ({hits}/{slots}); changed top {K}: {changed[variant]}/{len(events)}")


if __name__ == "__main__":
    main()
