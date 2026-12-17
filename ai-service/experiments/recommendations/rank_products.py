import argparse
import math
import re
from collections import Counter
from dataclasses import dataclass

from .validate_dataset import build_event_text, index_by_id, read_rows


PRODUCT_TEXT_FIELDS = ("name", "category", "description", "tags")
TOKEN_PATTERN = re.compile(r"\b\w{2,}\b")


def term_counts(text: str) -> Counter[str]:
    return Counter(TOKEN_PATTERN.findall(text.casefold()))


@dataclass(frozen=True)
class Recommendation:
    product_id: str
    name: str
    score: float


class ProductRanker:
    def __init__(self, products: dict[str, dict[str, str]]) -> None:
        self.products = products
        counts_by_product = {
            product_id: term_counts(" ".join(product[field] for field in PRODUCT_TEXT_FIELDS))
            for product_id, product in products.items()
        }
        document_frequency: Counter[str] = Counter()
        for counts in counts_by_product.values():
            document_frequency.update(counts.keys())

        self.idf = {
            term: math.log((1 + len(products)) / (1 + frequency)) + 1
            for term, frequency in document_frequency.items()
        }
        self.product_vectors = {
            product_id: self._unit_vector(counts)
            for product_id, counts in counts_by_product.items()
        }

    def _unit_vector(self, counts: Counter[str]) -> dict[str, float]:
        weights = {
            term: count * self.idf[term]
            for term, count in counts.items()
            if term in self.idf
        }
        norm = math.sqrt(sum(weight ** 2 for weight in weights.values()))
        return {term: weight / norm for term, weight in weights.items()} if norm else {}

    def rank(self, name: str, description: str | None = None) -> list[Recommendation]:
        query = self._unit_vector(term_counts(build_event_text(name, description)))
        matches = []
        for product_id, vector in self.product_vectors.items():
            score = sum(weight * vector.get(term, 0.0) for term, weight in query.items())
            if score > 0:
                matches.append(Recommendation(product_id, self.products[product_id]["name"], score))

        return sorted(matches, key=lambda result: (-result.score, result.product_id))[:3]


def main() -> None:
    parser = argparse.ArgumentParser(description="Show the top 3 products for a dataset event.")
    parser.add_argument("event_id", help="Event ID from events.csv")
    args = parser.parse_args()

    events = index_by_id(
        read_rows("events.csv", {"id", "name", "description"}), "id", "events.csv"
    )
    event = events.get(args.event_id)
    if event is None:
        parser.error(f"unknown event ID: {args.event_id}")

    products = index_by_id(
        read_rows("products.csv", {"product_id", *PRODUCT_TEXT_FIELDS}),
        "product_id",
        "products.csv",
    )
    ranker = ProductRanker(products)
    print(f"{args.event_id} - {event['name']}")
    variants = (
        ("A (name)", ranker.rank(event["name"])),
        ("B (name + description)", ranker.rank(event["name"], event["description"])),
    )
    for variant, recommendations in variants:
        print(variant)
        if not recommendations:
            print("  No products with positive cosine similarity.")
        for position, result in enumerate(recommendations, start=1):
            print(f"  {position}. {result.product_id} - {result.name} ({result.score:.6f})")


if __name__ == "__main__":
    main()
