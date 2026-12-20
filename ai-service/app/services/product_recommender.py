import csv
from functools import lru_cache

from app.core.exceptions import ConfigurationError
from app.schemas.recommendation import RecommendedProduct
from experiments.recommendations.evaluate import K
from experiments.recommendations.evaluate_recommendation_fixes_dev import rank_with_fixes
from experiments.recommendations.evaluate_usage_tags_dev import enrich_usage_tags
from experiments.recommendations.rank_products import PRODUCT_TEXT_FIELDS, ProductRanker
from experiments.recommendations.validate_dataset import index_by_id, read_rows


class ProductRecommender:
    def __init__(self, catalog: dict[str, dict[str, str]]) -> None:
        self.products = enrich_usage_tags(catalog)
        self.tags = {
            product_id: {tag.strip().casefold() for tag in product["tags"].split(";") if tag.strip()}
            for product_id, product in self.products.items()
        }
        self.ranker = ProductRanker(self.products)

    def recommend(self, name: str, description: str | None) -> list[RecommendedProduct]:
        candidates = self.ranker.rank_candidates(name, description)
        _, _, _, top = rank_with_fixes(name, description, candidates, self.products, self.tags)
        return [
            RecommendedProduct(
                product_id=product_id,
                name=self.products[product_id]["name"],
                category=self.products[product_id]["category"],
            )
            for product_id in top[:K]
        ]


@lru_cache(maxsize=1)
def get_product_recommender() -> ProductRecommender:
    try:
        catalog = index_by_id(
            read_rows("products.csv", {"product_id", *PRODUCT_TEXT_FIELDS}),
            "product_id",
            "products.csv",
        )
        return ProductRecommender(catalog)
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as error:
        raise ConfigurationError("Unable to load the product recommendation model.") from error
