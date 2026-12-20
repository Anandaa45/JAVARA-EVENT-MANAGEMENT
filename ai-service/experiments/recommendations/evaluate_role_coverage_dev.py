import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from .evaluate import K
from .evaluate_category_roles_dev import ROLE_CUES, matching_values, rerank
from .evaluate_explicit_constraints_dev import detect_constraints, filter_candidates
from .evaluate_ingredient_fit_dev import apply_ingredient_constraints
from .evaluate_product_intent_dev import apply_ranking_rules
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows


@dataclass(frozen=True)
class IngredientRole:
    cue: str
    category: str
    tag: str
    excluded_tag: str = ""
    product_form: str = ""


SPICE = "Spice, Herb & Seasoning"
DRINK = "Coffee, Tea & Beyond"
ROLES = (
    IngredientRole(r"bunga telang|bunga berpigmen biru", "Super Food & Food Colorants", "bunga telang"),
    IngredientRole(r"rimpang", SPICE, "rimpang"),
    IngredientRole(r"rempah utuh", SPICE, "rempah", "rimpang", r"utuh|batang|whole|sticks?"),
    IngredientRole(r"serai|sereh|batang aromatik", SPICE, "serai"),
    IngredientRole(r"lada putih|merica putih", SPICE, "lada putih"),
    IngredientRole(r"bumbu tabur.*\blada hitam|taburan lada hitam", SPICE, "lada hitam"),
    IngredientRole(r"cuka aren", "Sauce & Condiments", "cuka aren"),
    IngredientRole(r"minyak (?:kelapa(?: netral| nonaroma)?|nabati)", "Coconut Oil", "minyak kelapa"),
    IngredientRole(r"garam laut", "Salt", "garam", "garam asap"),
    IngredientRole(r"(?<!berbasis )(?<!dari )teh hitam", DRINK, "teh hitam", "chai"),
    IngredientRole(r"chai (?:berbasis|dari) teh hitam", DRINK, "chai", product_form=r"teh hitam|black tea"),
    IngredientRole(r"kopi hitam", DRINK, "kopi"),
    IngredientRole(r"gula batu", "Sweetener", "gula batu"),
    IngredientRole(
        r"pemanis (?:harus |wajib )?(?:dalam bentuk )?cair|larutan nira cair|nira cair|sirup aren",
        "Sweetener",
        "sirup",
    ),
)
NEGATION = re.compile(r"\b(?:tanpa|bukan|hindari|jangan|dilarang|tidak)\b")


def requested_roles(name: str, description: str | None) -> list[IngredientRole]:
    clauses = []
    for field in (name, description or ""):
        for clause in re.split(r"[.;!?\n]", field.casefold()):
            clause = re.sub(r"\bgaram laut tanpa (?:aroma )?asap\b", "garam laut", clause)
            if not NEGATION.search(clause):
                clauses.append(clause)
    return [
        role
        for role in ROLES
        if any(re.search(rf"\b(?:{role.cue})\b", clause) for clause in clauses)
    ]


def add_role_coverage(
    baseline: list[str],
    roles: list[IngredientRole],
    eligible: list[Recommendation],
    products: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
    text: str,
) -> tuple[list[str], int, int]:
    protected: set[str] = set()
    uncovered: list[list[Recommendation]] = []
    for role in roles:
        pool = [
            item
            for item in eligible
            if products[item.product_id]["category"] == role.category
            and role.tag in tags[item.product_id]
            and role.excluded_tag not in tags[item.product_id]
            and (
                not role.product_form
                or re.search(
                    rf"\b(?:{role.product_form})\b",
                    f"{item.name} {products[item.product_id]['description']}".casefold(),
                )
            )
        ]
        matching_ids = {item.product_id for item in pool}
        existing = next((pid for pid in baseline if pid in matching_ids and pid not in protected), None)
        if existing is not None:
            protected.add(existing)
        elif pool:
            uncovered.append(pool)

    additions: list[str] = []
    ingredient_tags = matching_values(text, ROLE_CUES)
    for pool in uncovered:
        if len(protected) + len(additions) == K:
            break
        available = [
            item for item in pool
            if item.product_id not in protected and item.product_id not in additions
        ]
        additions.extend(rerank(available, products, set(), ingredient_tags, 1.0, 1.5)[:1])

    # Free only unprotected baseline slots, starting with the lowest-ranked product.
    kept = list(baseline)
    while len(kept) + len(additions) > K:
        dropped = next(pid for pid in reversed(kept) if pid not in protected)
        kept.remove(dropped)
    return kept + additions, len(protected), len(additions)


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
    totals: Counter[str] = Counter()
    print(f"TF-IDF B on {len(events)} dev events, {len(products)} products")
    for event_id, event in sorted(events.items()):
        name, description = event["name"], event["description"]
        text = build_event_text(name, description).casefold()
        candidates = ranker.rank_candidates(name, description)
        _, baseline, mode = apply_ranking_rules(text, candidates, products, tags)
        roles = requested_roles(name, description) if mode != "gift type" else []
        eligible = apply_ingredient_constraints(text, candidates, products, tags)
        eligible = filter_candidates(detect_constraints(text), eligible, products, tags)
        variant, covered, added = add_role_coverage(baseline, roles, eligible, products, tags, text)

        baseline_hits = len(relevant[event_id].intersection(baseline))
        variant_hits = len(relevant[event_id].intersection(variant))
        totals.update(baseline=baseline_hits, variant=variant_hits, changed=int(baseline != variant))
        totals.update(requested=len(roles), covered=covered, added=added)
        print(f"{event_id}: {baseline_hits}/{K} -> {variant_hits}/{K} | roles {covered}/{len(roles)} +{added}")
        if baseline != variant:
            print("  Before:", ", ".join(products[pid]["name"] for pid in baseline))
            print("  After: ", ", ".join(products[pid]["name"] for pid in variant))

    slots = len(events) * K
    for key, label in (("baseline", "Locked baseline"), ("variant", "Ingredient role coverage")):
        hits = totals[key]
        print(f"{label}: {hits / slots:.2%} ({hits}/{slots})")
    print(
        f"Roles covered: {totals['covered']}/{totals['requested']} -> "
        f"{totals['covered'] + totals['added']}/{totals['requested']}"
    )
    print(f"Top {K} changed: {totals['changed']}/{len(events)}")


if __name__ == "__main__":
    main()
