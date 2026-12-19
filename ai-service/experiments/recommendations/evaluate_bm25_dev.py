import math
from collections import Counter, defaultdict
from .evaluate import K
from .evaluate_product_intent_dev import apply_ranking_rules
from .evaluate_usage_tags_dev import enrich_usage_tags
from .rank_products import PRODUCT_TEXT_FIELDS, ProductRanker, Recommendation, term_counts
from .validate_dataset import EXPECTED_SPLITS, build_event_text, index_by_id, read_rows

K1 = 1.2
B = 0.75

class BM25Ranker:
    def __init__(self, products: dict[str, dict[str, str]]) -> None:
        self.product_names = {pid: product["name"] for pid, product in products.items()}
        self.documents = {
            pid: term_counts(" ".join(product[field] for field in PRODUCT_TEXT_FIELDS))
            for pid, product in products.items()
        }
        document_frequency: Counter[str] = Counter()
        for counts in self.documents.values():
            document_frequency.update(counts.keys())
        document_count = len(products)
        self.idf = {
            term: math.log1p((document_count - frequency + 0.5) / (frequency + 0.5))
            for term, frequency in document_frequency.items()
        }
        lengths = {pid: sum(counts.values()) for pid, counts in self.documents.items()}
        average_length = sum(lengths.values()) / document_count if document_count else 0.0
        self.length_penalties = {
            pid: K1 * (1 - B + B * length / average_length) if average_length else K1
            for pid, length in lengths.items()
        }

    def rank_candidates(self, name: str, description: str | None = None) -> list[Recommendation]:
        query_terms = term_counts(build_event_text(name, description)).keys()
        matches = []
        for pid, counts in self.documents.items():
            penalty = self.length_penalties[pid]
            score = sum(
                self.idf[term] * counts[term] * (K1 + 1) / (counts[term] + penalty)
                for term in query_terms
                if term in counts
            )
            if score > 0:
                matches.append(Recommendation(pid, self.product_names[pid], score))
        return sorted(matches, key=lambda item: (-item.score, item.product_id))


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
    models = {"TF-IDF B": ProductRanker(products), "BM25": BM25Ranker(products)}
    totals: Counter[str] = Counter()
    zeros: Counter[str] = Counter()
    print(f"{len(dev_ids)} dev events, {len(products)} products; BM25 k1={K1}, b={B}")
    print(f"{'Event':<10} {'TF-IDF B':>9} {'BM25':>8}")
    for event_id, event in sorted(events.items()):
        args = event["name"], event["description"]
        text = build_event_text(*args).casefold()
        top_by_model = {}
        hits_by_model = {}
        for variant, model in models.items():
            candidates = model.rank_candidates(*args)
            _, top, _ = apply_ranking_rules(text, candidates, products, tags)
            hits = len(relevant[event_id].intersection(top))
            top_by_model[variant] = top
            hits_by_model[variant] = hits
            totals[variant] += hits
            zeros[variant] += hits == 0

        print(f"{event_id:<10} {hits_by_model['TF-IDF B']:>7}/{K} {hits_by_model['BM25']:>6}/{K}")
        if hits_by_model["TF-IDF B"] != hits_by_model["BM25"]:
            for variant, top in top_by_model.items():
                print(f"  {variant:<8} {', '.join(top) or '(empty)'}")

    slots = len(dev_ids) * K
    for variant in models:
        hits = totals[variant]
        print(f"{variant:<8} Precision@{K}: {hits / slots:.2%} ({hits}/{slots}); 0/{K}: {zeros[variant]}")


if __name__ == "__main__":
    main()
