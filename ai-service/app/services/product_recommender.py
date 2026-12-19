import csv
from functools import lru_cache

from app.core.exceptions import ConfigurationError
from app.schemas.recommendation import RecommendedProduct
from experiments.recommendations.rank_products import ProductRanker
from experiments.recommendations.validate_dataset import index_by_id, read_rows


class ProductRecommender:
    def __init__(self, ranker: ProductRanker, categories: dict[str, str]) -> None:
        self.ranker = ranker
        self.categories = categories

    def recommend(self, name: str, description: str | None) -> list[RecommendedProduct]:
        return [
            RecommendedProduct(
                product_id=result.product_id,
                name=result.name,
                category=self.categories[result.product_id],
            )
            for result in self.ranker.rank(name, description)
        ]


@lru_cache(maxsize=1)
def get_product_recommender() -> ProductRecommender:
    try:
        ranker = ProductRanker.load_model_b()
        products = index_by_id(
            read_rows("products.csv", {"product_id", "category"}),
            "product_id",
            "products.csv",
        )
        categories = {
            product_id: products[product_id]["category"]
            for product_id in ranker.product_names
        }
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as error:
        raise ConfigurationError("Unable to load the product recommendation model.") from error
    return ProductRecommender(ranker, categories)
