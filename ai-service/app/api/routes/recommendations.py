from fastapi import APIRouter, Depends

from app.api.dependencies import verify_api_key
from app.schemas.api import ErrorResponse
from app.schemas.recommendation import RecommendationRequest, RecommendationResponse
from app.services.product_recommender import ProductRecommender, get_product_recommender


router = APIRouter(
    prefix="/api/v1/recommendations",
    tags=["Recommendations"],
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)


@router.post("/products", response_model=RecommendationResponse)
def recommend_products(
    request: RecommendationRequest,
    recommender: ProductRecommender = Depends(get_product_recommender),
) -> RecommendationResponse:
    return RecommendationResponse(
        items=recommender.recommend(request.name, request.description),
    )
