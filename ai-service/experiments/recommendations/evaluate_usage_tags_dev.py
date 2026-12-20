from collections import defaultdict
from dataclasses import dataclass

from .evaluate import K
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker
from .validate_dataset import EXPECTED_SPLITS, index_by_id, read_rows


RICE_GUIDE = "https://javara.co.id/jenis-beras-sehat-tidak-hanya-beras-putih-dan-beras-merah-saja-yang-kaya-nutrisi/"
PUTU_MAYANG = "https://javara.co.id/resep-putu-mayang-jajanan-pasar-manis-dan-lembut/"
CENIL = "https://javara.co.id/resep-cenil-tepung-sagu-camilan-tradisional-manis-legit/"
DIMSUM = "https://javara.co.id/resep-dimsum-gluten-free-ayam-udang-jamur-cocok-untuk-menu-camilan-sore-hari/"
SPICE_GUIDE = "https://javara.co.id/javara-kemchicks/herbs-spices/"


@dataclass(frozen=True)
class UsageTags:
    terms: tuple[str, ...]
    sources: tuple[str, ...]

USAGE_TAGS = {
    "JV-menthik-wangi-white-rice": UsageTags(
        ("nasi pulen", "tekstur lembut", "aroma harum", "hidangan harian"), (RICE_GUIDE,)
    ),
    "JV-menthik-wangi-brown-rice": UsageTags(
        ("nasi goreng", "tekstur lembut", "aroma harum"), (RICE_GUIDE,)
    ),
    "JV-menthik-susu-white-rice": UsageTags(
        ("nasi pulen", "tekstur lengket", "sushi"), (RICE_GUIDE,)
    ),
    "JV-cempo-hitam-black-rice": UsageTags(
        ("nasi goreng", "tekstur empuk", "salad nasi"), (RICE_GUIDE,)
    ),
    "JV-andel-abang-red-rice": UsageTags(
        ("nasi harian", "tekstur lembut", "salad nasi"), (RICE_GUIDE,)
    ),
    "JV-saudah-pink-rice": UsageTags(("nasi pulen", "tekstur lembut"), (RICE_GUIDE,)),
    "JV-organic-rice-flour": UsageTags(
        ("kudapan kukus", "jajanan pasar", "putu mayang", "tekstur lembut"), (PUTU_MAYANG,)
    ),
    "JV-papua-sago-starch": UsageTags(
        ("kudapan kukus", "jajanan pasar", "putu mayang", "cenil tradisional", "kulit dimsum"),
        (PUTU_MAYANG, CENIL, DIMSUM),
    ),
    "JV-modified-cassava-flour": UsageTags(("kudapan kukus", "kulit dimsum"), (DIMSUM,)),
    "JV-candlenut": UsageTags(("bumbu dapur", "kuah", "saus"), (SPICE_GUIDE,)),
    "JV-turmeric": UsageTags(("nasi kuning", "soto", "kari"), (SPICE_GUIDE,)),
}


def enrich_usage_tags(products: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    enriched = products.copy()
    for product_id, usage in USAGE_TAGS.items():
        product = products[product_id]
        tags = dict.fromkeys(
            tag.strip().casefold()
            for tag in (*product["tags"].split(";"), *usage.terms)
            if tag.strip()
        )
        enriched[product_id] = {**product, "tags": ";".join(tags)}
    return enriched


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
    baseline = ProductRanker(products)
    enriched = ProductRanker(enrich_usage_tags(products))
    baseline_scores = []
    enriched_scores = []
    print(f"B on {len(dev_ids)} dev events, {len(products)} products, {len(USAGE_TAGS)} enriched")
    print(f"{'Event':<10} {'Baseline':>8} {'Usage':>7}")
    for event_id in sorted(dev_ids):
        event = events[event_id]
        args = event["name"], event["description"]
        before = baseline.rank(*args)
        after = enriched.rank(*args)
        before_hits = sum(item.product_id in relevant[event_id] for item in before[:K])
        after_hits = sum(item.product_id in relevant[event_id] for item in after[:K])
        baseline_scores.append(before_hits)
        enriched_scores.append(after_hits)
        print(f"{event_id:<10} {before_hits:>6}/{K} {after_hits:>5}/{K}")
        if before_hits != after_hits:
            print(f"  baseline: {', '.join(item.product_id for item in before) or '(empty)'}")
            print(f"  usage:    {', '.join(item.product_id for item in after) or '(empty)'}")

    slots = len(dev_ids) * K
    for case, scores in (("Baseline", baseline_scores), ("Usage tags", enriched_scores)):
        hits = sum(scores)
        zero_events = sum(score == 0 for score in scores)
        print(f"{case} B Precision@{K}: {hits / slots:.2%} ({hits}/{slots}), 0/{K}: {zero_events}")


if __name__ == "__main__":
    main()
