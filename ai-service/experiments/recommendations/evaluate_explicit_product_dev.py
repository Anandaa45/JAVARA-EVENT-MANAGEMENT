import re
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from .evaluate import K
from .evaluate_product_intent_dev import apply_ranking_rules
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows

EXACT_MATCH_BOOST = 2.0
RICE_COLORS = r"merah(?!\s+muda\b)|cokelat|hitam|putih|ungu"
RICE_LIST = re.compile(
    rf"\bberas\s+(?:{RICE_COLORS})\b(?:(?:\s*,\s*|\s+)(?:dan\s+)?(?:beras\s+)?"
    rf"(?:{RICE_COLORS})\b)*"
)
NOODLE_TYPE = r"mi(?:e)?(?: sayur)?"
NOODLE_VARIANTS = {
    "merah": ("tomat", "cabai merah"),
    "ungu": ("ubi ungu",),
    "brokoli": ("brokoli",),
    "kelor": ("kelor",),
    "wortel": ("wortel",),
    "tomat": ("tomat",),
}
NOODLE_VARIANT_TERMS = "|".join(NOODLE_VARIANTS)
NOODLE_LIST = re.compile(
    rf"\b{NOODLE_TYPE}\s+(?:{NOODLE_VARIANT_TERMS})\b"
    rf"(?:(?:\s*,\s*|\s+)(?:dan\s+)?(?:{NOODLE_TYPE}\s+)?(?:{NOODLE_VARIANT_TERMS})\b)*"
)
NEGATION = re.compile(r"\b(?:tanpa|bukan|hindari|jangan|dilarang|tidak)\b")


@dataclass(frozen=True)
class ProductMatch:
    category: str
    tags: frozenset[str]
    excluded_tag: str = ""


def requested_products(name: str, description: str | None) -> set[ProductMatch]:
    matches: set[ProductMatch] = set()
    for field in (name, description or ""):
        for clause in re.split(r"[.;!?\n]", field.casefold()):
            if NEGATION.search(clause):
                continue
            matches.update(clause_matches(clause))
    return matches


def clause_matches(text: str) -> set[ProductMatch]:
    matches = set()
    rice = "Rice, Grains & Beans"
    for color, pattern in (("hitam", r"hitam|gelap"), ("putih", "putih")):
        if re.search(rf"\bketan\s+(?:{pattern})\b", text):
            matches.add(ProductMatch(rice, frozenset({f"ketan {color}"})))
    if not re.search(r"\b(?:campuran beras|beras campur(?:an)?)\b", text):
        for phrase in RICE_LIST.findall(text):
            for color in re.findall(rf"\b(?:{RICE_COLORS})\b", phrase):
                matches.add(ProductMatch(rice, frozenset({f"beras {color}"}), "beras campur"))

    spice = "Spice, Herb & Seasoning"
    for pattern, tag in (
        (r"kayu manis", "kayu manis"),
        (r"(?<!fuli )pala", "pala"),
        (r"cengkih|cengkeh", "cengkih"),
        (r"kemukus", "kemukus"),
        (r"lada hitam|merica hitam", "lada hitam"),
        (r"lada putih|merica putih", "lada putih"),
    ):
        if re.search(rf"\b(?:{pattern})\b", text):
            matches.add(ProductMatch(spice, frozenset({tag})))

    for phrase in NOODLE_LIST.findall(text):
        for variant in re.findall(rf"\b(?:{NOODLE_VARIANT_TERMS})\b", phrase):
            for ingredient in NOODLE_VARIANTS[variant]:
                matches.add(ProductMatch("Pasta & Noodle", frozenset({"mi", ingredient})))

    if re.search(r"\bgula kelapa(?:\s+\w+){0,3}\s+kristal\b|\bgula kristal kelapa\b", text):
        forms = ("kristal kasar", "granula", "kristal halus")
        specified = [form for form in forms if re.search(rf"\b{form}\b", text)]
        for form in specified or forms:
            matches.add(ProductMatch("Sweetener", frozenset({"gula kelapa", form})))
    if re.search(r"\bgula (?:aren kristal|kristal aren)\b", text):
        matches.add(ProductMatch("Sweetener", frozenset({"gula aren", "kristal"})))
    return matches


def boost_explicit_matches(
    candidates: list[Recommendation],
    products: dict[str, dict[str, str]],
    tags: dict[str, set[str]],
    requested: set[ProductMatch],
) -> tuple[list[Recommendation], int]:
    boosted = [
        replace(item, score=item.score * EXACT_MATCH_BOOST)
        if any(
            match.category == products[item.product_id]["category"]
            and match.tags <= tags[item.product_id]
            and match.excluded_tag not in tags[item.product_id]
            for match in requested
        )
        else item
        for item in candidates
    ]
    return boosted, sum(after is not before for before, after in zip(candidates, boosted))


def main() -> None:
    dev_ids = {
        row["event_id"]
        for row in read_rows("event_splits.csv", {"event_id", "split"})
        if row["split"] == "dev"
    }
    if len(dev_ids) != EXPECTED_SPLITS["dev"]:
        raise ValueError(f"Expected {EXPECTED_SPLITS['dev']} dev events, found {len(dev_ids)}")
    events = index_by_id(
        [row for row in read_rows("events.csv", {"id", "name", "description"}) if row["id"] in dev_ids],
        "id",
        "events.csv",
    )
    if events.keys() != dev_ids:
        raise ValueError("Missing dev events")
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
    print(f"TF-IDF B on {len(events)} dev events, {len(products)} products, boost={EXACT_MATCH_BOOST:g}x")
    for event_id, event in sorted(events.items()):
        name, description = event["name"], event["description"]
        event_text = build_event_text(name, description).casefold()
        candidates = ranker.rank_candidates(name, description)
        _, baseline, _ = apply_ranking_rules(event_text, candidates, products, tags)
        boosted, count = boost_explicit_matches(candidates, products, tags, requested_products(name, description))
        _, variant, _ = apply_ranking_rules(event_text, boosted, products, tags)
        baseline_hits = len(relevant[event_id].intersection(baseline))
        variant_hits = len(relevant[event_id].intersection(variant))
        totals.update(
            baseline=baseline_hits,
            variant=variant_hits,
            activated=int(count > 0),
            changed=int(baseline != variant),
        )
        print(f"{event_id}: {baseline_hits}/{K} -> {variant_hits}/{K} | boosted candidates: {count}")
        if baseline != variant:
            print("  Before:", ", ".join(products[pid]["name"] for pid in baseline))
            print("  After: ", ", ".join(products[pid]["name"] for pid in variant))

    slots = len(events) * K
    for key, label in (("baseline", "Locked baseline"), ("variant", "Explicit product priority")):
        hits = totals[key]
        print(f"{label}: {hits / slots:.2%} ({hits}/{slots})")
    print(f"Activated: {totals['activated']}/{len(events)} | top {K} changed: {totals['changed']}/{len(events)}")


if __name__ == "__main__":
    main()
