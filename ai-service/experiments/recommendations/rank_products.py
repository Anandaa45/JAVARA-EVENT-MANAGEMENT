import argparse
import json
import math
import re
from collections import Counter
from collections.abc import Mapping, Set
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from .validate_dataset import build_event_text, index_by_id, read_rows


PRODUCT_TEXT_FIELDS = ("name", "category", "description", "tags")
TOKEN_PATTERN = re.compile(r"\b\w{2,}\b")
MODEL_B_PATH = (
    Path(__file__).resolve().parents[2] / "artifacts" / "recommendations" / "tfidf_b.json"
)
MODEL_FORMAT_VERSION = 1


def term_counts(text: str) -> Counter[str]:
    return Counter(TOKEN_PATTERN.findall(text.casefold()))


@dataclass(frozen=True)
class Recommendation:
    product_id: str
    name: str
    score: float


class ProductRanker:
    def __init__(self, products: dict[str, dict[str, str]]) -> None:
        self.product_names = {product_id: product["name"] for product_id, product in products.items()}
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

    def save_model_b(self, path: Path = MODEL_B_PATH) -> None:
        payload = {
            "format_version": MODEL_FORMAT_VERSION,
            "configuration": "B",
            "idf": self.idf,
            "product_names": self.product_names,
            "product_vectors": self.product_vectors,
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=path.parent) as directory:
            temporary_path = Path(directory) / path.name
            with temporary_path.open("w", encoding="utf-8", newline="\n") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2, sort_keys=True)
                file.write("\n")
            temporary_path.replace(path)

    @classmethod
    def load_model_b(cls, path: Path = MODEL_B_PATH) -> "ProductRanker":
        with path.open(encoding="utf-8") as file:
            payload = json.load(file)
        if payload["format_version"] != MODEL_FORMAT_VERSION or payload["configuration"] != "B":
            raise ValueError(f"Unsupported model B artifact: {path}")
        ranker = cls.__new__(cls)
        ranker.idf = payload["idf"]
        ranker.product_names = payload["product_names"]
        ranker.product_vectors = payload["product_vectors"]
        return ranker

    def _unit_vector(self, counts: Mapping[str, float]) -> dict[str, float]:
        weights = {
            term: count * self.idf[term]
            for term, count in counts.items()
            if term in self.idf
        }
        norm = math.sqrt(sum(weight ** 2 for weight in weights.values()))
        return {term: weight / norm for term, weight in weights.items()} if norm else {}

    def rank(
        self,
        name: str,
        description: str | None = None,
        *,
        excluded_product_ids: Set[str] = frozenset(),
    ) -> list[Recommendation]:
        return self.rank_candidates(
            name, description, excluded_product_ids=excluded_product_ids
        )[:3]

    def rank_candidates(
        self,
        name: str,
        description: str | None = None,
        *,
        excluded_product_ids: Set[str] = frozenset(),
        query_term_multipliers: Mapping[str, float] | None = None,
    ) -> list[Recommendation]:
        counts = term_counts(build_event_text(name, description))
        query_counts: Mapping[str, float] = counts
        if query_term_multipliers:
            query_counts = {
                term: count * query_term_multipliers.get(term, 1.0)
                for term, count in counts.items()
            }
        query = self._unit_vector(query_counts)
        matches = []
        for product_id, vector in self.product_vectors.items():
            if product_id in excluded_product_ids:
                continue
            score = sum(weight * vector.get(term, 0.0) for term, weight in query.items())
            if score > 0:
                matches.append(Recommendation(product_id, self.product_names[product_id], score))

        return sorted(matches, key=lambda result: (-result.score, result.product_id))


def fit_catalog_ranker() -> ProductRanker:
    products = index_by_id(
        read_rows("products.csv", {"product_id", *PRODUCT_TEXT_FIELDS}),
        "product_id",
        "products.csv",
    )
    return ProductRanker(products)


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

    ranker = fit_catalog_ranker()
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
