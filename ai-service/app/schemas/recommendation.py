from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints


class RecommendationRequest(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    description: str | None = None
    event_id: str | int | None = None


class RecommendedProduct(BaseModel):
    product_id: str
    name: str
    category: str


class RecommendationResponse(BaseModel):
    source: Literal["model"] = "model"
    items: list[RecommendedProduct] = Field(max_length=3)
