import re
from collections import defaultdict
from .evaluate import K
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker
from .validate_dataset import EXPECTED_SPLITS, index_by_id, read_rows

TERM_EQUIVALENTS = {
    "beras": ("rice", "nasi"),
    "ketan": ("glutinous rice", "sticky rice", "beras ketan", "ketan"),
    "tepung_beras": ("rice flour", "tepung beras", "beras giling"),
    "tepung_singkong": ("cassava flour", "modified cassava flour", "tepung singkong", "mocaf"),
    "pati_sagu": ("sago starch flour", "sago starch", "sago flour", "pati sagu", "tepung sagu"),
    "tepung": ("flour",),
    "kacang_hijau": ("mung bean", "mung beans", "kacang hijau"),
    "kacang_mete": ("cashew", "cashews", "kacang mete", "mete"),
    "minyak_kelapa": ("coconut cooking oil", "coconut oil", "minyak kelapa"),
    "gula_kelapa": ("coconut sugar", "gula kelapa"),
    "gula_aren": ("arenga sugar", "gula aren"),
    "serai": ("lemongrass", "sereh"),
    "telang": ("blue pea flower", "butterfly pea flower", "bunga telang", "telang"),
    "kayu_manis": ("cassia cinnamon", "cinnamon", "kayu manis"),
    "cengkih": ("clove", "cloves", "cengkeh"),
    "jahe": ("ginger",),
    "kunyit": ("turmeric",),
    "lada": ("pepper", "merica"),
    "pala": ("nutmeg",),
    "kapulaga": ("cardamom", "kapol"),
    "kemiri": ("candlenut",),
    "rempah": ("spice", "spices"),
    "bumbu": ("seasoning", "seasonings"),
    "kukus": ("steam", "steamed", "steaming"),
    "panggang": ("bakar", "grill", "grilled", "grilling", "roast", "roasted"),
    "kudapan": ("snack", "snacks", "camilan"),
    "biskuit": ("biscuit", "biscuits", "cookie", "cookies"),
    "bubur": ("porridge",),
    "karamel": ("caramel",),
}
ALIASES = {
    alias: canonical
    for canonical, equivalents in TERM_EQUIVALENTS.items()
    for alias in equivalents
}

ALIAS_PATTERN = re.compile(
    r"\b(?:" + "|".join(re.escape(alias) for alias in sorted(ALIASES, key=len, reverse=True)) + r")\b"
)

def normalize_terms(text: str) -> str:
    return ALIAS_PATTERN.sub(lambda match: ALIASES[match.group()], text.casefold())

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
    normalized_products = {
        product_id: {field: normalize_terms(row[field]) for field in PRODUCT_TEXT_FIELDS}
        for product_id, row in products.items()
    }
    baseline = ProductRanker(products)
    bilingual = ProductRanker(normalized_products)

    print(f"B on {len(dev_ids)} dev events, {len(products)} products")
    print(f"{'Event':<10} {'Baseline':>8} {'Bilingual':>9}")
    baseline_hits = bilingual_hits = 0
    for event_id in sorted(dev_ids):
        event = events[event_id]
        name, description = event["name"], event["description"]
        before = baseline.rank(name, description)
        after = bilingual.rank(normalize_terms(name), normalize_terms(description))
        before_hits = sum(item.product_id in relevant[event_id] for item in before[:K])
        after_hits = sum(item.product_id in relevant[event_id] for item in after[:K])
        baseline_hits += before_hits
        bilingual_hits += after_hits
        print(f"{event_id:<10} {before_hits:>6}/{K} {after_hits:>7}/{K}")
        if before_hits != after_hits:
            print(f"  baseline:  {', '.join(item.product_id for item in before)}")
            print(f"  bilingual: {', '.join(item.product_id for item in after)}")

    slots = len(dev_ids) * K
    print(f"Baseline B Precision@{K}: {baseline_hits / slots:.2%} ({baseline_hits}/{slots})")
    print(f"Bilingual B Precision@{K}: {bilingual_hits / slots:.2%} ({bilingual_hits}/{slots})")

if __name__ == "__main__":
    main()
